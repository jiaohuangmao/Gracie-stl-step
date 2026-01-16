# STL to STEP Converter

🔄 将 STL (网格) 文件转换为 STEP (实体) 格式的工具。

## 功能特点

- ✅ 支持 ASCII 和 Binary STL 格式
- ✅ 自动缝合三角网格为边界表示 (B-Rep)
- ✅ 尝试将封闭网格转换为实体
- ✅ 支持多种 STEP 协议 (AP203, AP214, AP242)
- ✅ 提供命令行和 Web 界面两种使用方式
- ✅ 自动修复几何和拓扑问题

## 安装依赖

```bash
pip install numpy-stl cadquery-ocp flask
```

## 使用方法

### 命令行

```bash
# 基本用法
python stl_to_step.py input.stl output.step

# 自动生成输出文件名 (input.step)
python stl_to_step.py input.stl

# 高级选项
python stl_to_step.py input.stl -t 0.001        # 调整缝合容差
python stl_to_step.py input.stl --no-solid      # 不创建实体
python stl_to_step.py input.stl -p AP242        # 使用 AP242 协议
```

### 命令行参数

| 参数 | 说明 |
|------|------|
| `input` | 输入 STL 文件路径 |
| `output` | 输出 STEP 文件路径 (可选) |
| `-t, --tolerance` | 缝合容差 (默认: 1e-6) |
| `--no-solid` | 不尝试创建实体，只输出壳 |
| `-p, --protocol` | STEP 协议: AP203, AP214 (默认), AP242 |

### Web 界面

```bash
python app.py
```

然后在浏览器中打开 `http://localhost:5000`

Web 界面支持：
- 📁 拖放或点击上传 STL 文件
- ⚙️ 配置转换选项
- ⬇️ 转换后直接下载 STEP 文件

## 项目结构

```
.
├── stl_to_step.py      # 核心转换模块
├── app.py              # Flask Web 界面
├── create_test_stl.py  # 测试文件生成脚本
├── requirements.txt    # Python 依赖
└── README.md           # 项目说明
```

## 技术说明

### 格式差异

| 格式 | 类型 | 特点 |
|------|------|------|
| STL | 三角网格 | 只包含三角形面片，无拓扑信息 |
| STEP | B-Rep 实体 | 包含完整的几何和拓扑信息 |

### 转换流程

1. **读取 STL** - 解析三角网格数据
2. **网格缝合** - 将相邻三角形缝合成连续的壳
3. **创建实体** - 对封闭网格尝试转换为实体
4. **形状修复** - 修复可能的几何/拓扑问题
5. **写入 STEP** - 输出标准 STEP 格式文件

### 使用的技术

- **Open CASCADE Technology (OCCT)** - 工业级开源 CAD 内核
- **cadquery-ocp** - OCCT 的 Python 绑定
- **Flask** - Web 界面框架

## 注意事项

⚠️ **转换质量取决于输入 STL 的质量**

- 对于有缝隙的网格，可能需要增大 `tolerance` 参数
- 非流形网格可能无法正确缝合
- 开放网格（非封闭）无法转换为实体

## 示例

```bash
# 创建测试文件
python create_test_stl.py

# 转换立方体
python stl_to_step.py test_cube.stl

# 转换球体
python stl_to_step.py test_sphere.stl
```

## License

MIT License
