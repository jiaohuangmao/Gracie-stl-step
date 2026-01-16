#!/usr/bin/env python3
"""
STL to STEP Converter
=====================
将 STL (网格) 文件转换为 STEP (实体) 格式

使用 Open CASCADE Technology (OCCT) 通过 cadquery-ocp 实现转换。

注意：STL 是网格格式，STEP 是实体/边界表示格式。
转换过程会将三角网格缝合成实体壳。

用法:
    python stl_to_step.py input.stl output.step
    python stl_to_step.py input.stl  # 输出到 input.step
"""

import sys
import os
import argparse
from pathlib import Path

# Open CASCADE imports
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.StlAPI import StlAPI_Reader
from OCP.TopoDS import TopoDS_Shape, TopoDS_Compound, TopoDS_Shell, TopoDS_Solid, TopoDS
from OCP.BRep import BRep_Builder
from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid
from OCP.TopAbs import TopAbs_SHELL as TopAbs_SHELL_TYPE
from OCP.ShapeFix import ShapeFix_Shape, ShapeFix_Solid
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SHELL
from OCP.IFSelect import IFSelect_RetDone
from OCP.Interface import Interface_Static


def read_stl(stl_path: str) -> TopoDS_Shape:
    """
    读取 STL 文件并返回 TopoDS_Shape
    
    Args:
        stl_path: STL 文件路径
        
    Returns:
        TopoDS_Shape: 读取的形状
    """
    print(f"📂 正在读取 STL 文件: {stl_path}")
    
    reader = StlAPI_Reader()
    shape = TopoDS_Shape()
    
    # 读取 STL 文件
    success = reader.Read(shape, stl_path)
    
    if not success:
        raise RuntimeError(f"无法读取 STL 文件: {stl_path}")
    
    print(f"✅ STL 文件读取成功")
    return shape


def repair_and_sew_mesh(shape: TopoDS_Shape, tolerance: float = 1e-6) -> TopoDS_Shape:
    """
    修复并缝合网格，将三角形面片缝合成壳或实体
    
    Args:
        shape: 输入的形状（三角网格）
        tolerance: 缝合容差
        
    Returns:
        TopoDS_Shape: 缝合后的形状
    """
    print(f"🔧 正在缝合网格 (容差: {tolerance})...")
    
    # 创建缝合器
    sewer = BRepBuilderAPI_Sewing(tolerance)
    sewer.SetNonManifoldMode(False)  # 只处理流形几何
    
    # 遍历所有面并添加到缝合器
    explorer = TopExp_Explorer(shape, TopAbs_FACE)
    face_count = 0
    
    while explorer.More():
        face = explorer.Current()
        sewer.Add(face)
        face_count += 1
        explorer.Next()
    
    print(f"   找到 {face_count} 个三角面片")
    
    # 执行缝合
    sewer.Perform()
    
    # 获取缝合结果
    sewn_shape = sewer.SewedShape()
    
    print(f"✅ 网格缝合完成")
    return sewn_shape


def try_make_solid(shape: TopoDS_Shape) -> TopoDS_Shape:
    """
    尝试将壳转换为实体
    
    Args:
        shape: 输入的形状（通常是壳）
        
    Returns:
        TopoDS_Shape: 转换后的形状（可能是实体）
    """
    print("🔨 尝试创建实体...")
    
    # 遍历所有壳并尝试转换为实体
    explorer = TopExp_Explorer(shape, TopAbs_SHELL)
    shells = []
    
    while explorer.More():
        shell = explorer.Current()
        shells.append(shell)
        explorer.Next()
    
    if not shells:
        print("   未找到壳，返回原始形状")
        return shape
    
    print(f"   找到 {len(shells)} 个壳")
    
    # 如果只有一个壳，尝试转换为实体
    if len(shells) == 1:
        try:
            # 使用 TopoDS.Shell_s 进行正确的类型转换
            shell = TopoDS.Shell_s(shells[0])
            maker = BRepBuilderAPI_MakeSolid(shell)
            if maker.IsDone():
                solid = maker.Solid()
                
                # 修复实体
                fixer = ShapeFix_Solid()
                fixer.Init(solid)
                fixer.Perform()
                fixed_solid = fixer.Solid()
                
                print("✅ 成功创建实体")
                return fixed_solid
        except Exception as e:
            print(f"   创建实体失败: {e}")
    
    print("   返回壳形状")
    return shape


def fix_shape(shape: TopoDS_Shape) -> TopoDS_Shape:
    """
    修复形状的几何和拓扑问题
    
    Args:
        shape: 输入的形状
        
    Returns:
        TopoDS_Shape: 修复后的形状
    """
    print("🔧 正在修复形状...")
    
    fixer = ShapeFix_Shape(shape)
    fixer.Perform()
    fixed_shape = fixer.Shape()
    
    print("✅ 形状修复完成")
    return fixed_shape


def write_step(shape: TopoDS_Shape, step_path: str, 
               application_protocol: str = "AP214") -> bool:
    """
    将形状写入 STEP 文件
    
    Args:
        shape: 要写入的形状
        step_path: STEP 文件路径
        application_protocol: STEP 应用协议 (AP203, AP214, AP242)
        
    Returns:
        bool: 是否成功
    """
    print(f"💾 正在写入 STEP 文件: {step_path}")
    print(f"   应用协议: {application_protocol}")
    
    # 设置 STEP 写入参数
    writer = STEPControl_Writer()
    
    # 设置应用协议
    if application_protocol == "AP203":
        Interface_Static.SetCVal_s("write.step.schema", "AP203")
    elif application_protocol == "AP214":
        Interface_Static.SetCVal_s("write.step.schema", "AP214CD")
    elif application_protocol == "AP242":
        Interface_Static.SetCVal_s("write.step.schema", "AP242DIS")
    
    # 设置单位为毫米
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    
    # 传输形状
    status = writer.Transfer(shape, STEPControl_AsIs)
    
    if status != IFSelect_RetDone:
        print(f"❌ 形状传输失败")
        return False
    
    # 写入文件
    status = writer.Write(step_path)
    
    if status != IFSelect_RetDone:
        print(f"❌ 文件写入失败")
        return False
    
    print(f"✅ STEP 文件写入成功")
    return True


def convert_stl_to_step(stl_path: str, step_path: str, 
                        tolerance: float = 1e-6,
                        make_solid: bool = True,
                        application_protocol: str = "AP214") -> bool:
    """
    将 STL 文件转换为 STEP 文件
    
    Args:
        stl_path: 输入 STL 文件路径
        step_path: 输出 STEP 文件路径
        tolerance: 缝合容差
        make_solid: 是否尝试创建实体
        application_protocol: STEP 应用协议
        
    Returns:
        bool: 是否成功
    """
    print("=" * 60)
    print("STL to STEP Converter")
    print("=" * 60)
    print()
    
    # 检查输入文件
    if not os.path.exists(stl_path):
        print(f"❌ 错误: STL 文件不存在: {stl_path}")
        return False
    
    file_size = os.path.getsize(stl_path)
    print(f"📁 输入文件: {stl_path}")
    print(f"   文件大小: {file_size / 1024:.2f} KB")
    print()
    
    try:
        # 1. 读取 STL
        shape = read_stl(stl_path)
        print()
        
        # 2. 缝合网格
        shape = repair_and_sew_mesh(shape, tolerance)
        print()
        
        # 3. 尝试创建实体
        if make_solid:
            shape = try_make_solid(shape)
            print()
        
        # 4. 修复形状
        shape = fix_shape(shape)
        print()
        
        # 5. 写入 STEP
        success = write_step(shape, step_path, application_protocol)
        print()
        
        if success:
            output_size = os.path.getsize(step_path)
            print("=" * 60)
            print("转换完成!")
            print(f"📁 输出文件: {step_path}")
            print(f"   文件大小: {output_size / 1024:.2f} KB")
            print("=" * 60)
            return True
        else:
            return False
            
    except Exception as e:
        print(f"❌ 转换失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="STL to STEP Converter - 将 STL 网格文件转换为 STEP 实体格式",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
    python stl_to_step.py model.stl model.step
    python stl_to_step.py model.stl  # 自动生成 model.step
    python stl_to_step.py model.stl -t 0.001 --no-solid
    python stl_to_step.py model.stl -p AP242
    
注意:
    STL 是三角网格格式，STEP 是 B-Rep 实体格式。
    转换过程会将三角网格缝合成实体壳/面。
    对于复杂或有缺陷的 STL 文件，可能需要调整容差参数。
        """
    )
    
    parser.add_argument(
        "input",
        help="输入 STL 文件路径"
    )
    
    parser.add_argument(
        "output",
        nargs="?",
        help="输出 STEP 文件路径 (可选，默认与输入同名)"
    )
    
    parser.add_argument(
        "-t", "--tolerance",
        type=float,
        default=1e-6,
        help="缝合容差 (默认: 1e-6)"
    )
    
    parser.add_argument(
        "--no-solid",
        action="store_true",
        help="不尝试创建实体，只输出壳"
    )
    
    parser.add_argument(
        "-p", "--protocol",
        choices=["AP203", "AP214", "AP242"],
        default="AP214",
        help="STEP 应用协议 (默认: AP214)"
    )
    
    args = parser.parse_args()
    
    # 处理输入输出路径
    stl_path = os.path.abspath(args.input)
    
    if args.output:
        step_path = os.path.abspath(args.output)
    else:
        # 自动生成输出文件名
        base = os.path.splitext(stl_path)[0]
        step_path = base + ".step"
    
    # 执行转换
    success = convert_stl_to_step(
        stl_path=stl_path,
        step_path=step_path,
        tolerance=args.tolerance,
        make_solid=not args.no_solid,
        application_protocol=args.protocol
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
