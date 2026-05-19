# 📦 项目上传指南

## 一、项目文件清单

以下是完整的项目文件结构，上传时需要保持这个目录结构：

```
项目根目录/
├── .coze                              # Coze 平台配置文件
├── pyproject.toml                     # Python 依赖配置
├── uv.lock                            # 依赖锁定文件
├── AGENTS.md                          # 项目结构说明
│
├── config/                            # 配置目录
│   └── script_gen_llm_cfg.json        # LLM 配置文件
│
└── src/                               # 源代码目录
    ├── main.py                        # 入口文件
    │
    └── graphs/                        # 工作流目录
        ├── __init__.py
        ├── state.py                   # 状态定义
        ├── graph.py                   # 主图编排
        ├── loop_graph.py              # 子图定义
        │
        └── nodes/                     # 节点目录
            ├── __init__.py
            ├── script_gen_node.py     # 脚本生成节点
            ├── image_gen_node.py      # 图片生成节点
            ├── audio_gen_node.py      # 配音生成节点
            ├── video_compose_node.py  # 视频合成节点
            └── batch_process_node.py  # 批量处理节点
```

---

## 二、上传到 Coze 平台步骤

### 方式一：通过 Git 仓库（推荐）

#### 步骤 1：初始化 Git 仓库

```bash
# 在项目根目录执行
cd /path/to/your/project

# 初始化 Git
git init

# 添加所有文件
git add .

# 提交
git commit -m "初始化抖音带货短视频生成工作流"

# 创建远程仓库（GitHub/GitLab/Gitee）
# 例如 GitHub:
# 1. 打开 https://github.com/new
# 2. 创建新仓库，如：douyin-video-workflow
# 3. 复制仓库地址

# 添加远程仓库
git remote add origin https://github.com/YOUR_USERNAME/douyin-video-workflow.git

# 推送代码
git push -u origin main
```

#### 步骤 2：在 Coze 平台关联仓库

1. 登录 [Coze 平台](https://www.coze.cn)
2. 进入 **工作空间** → **新建项目**
3. 选择 **从 Git 仓库导入**
4. 粘贴你的 Git 仓库地址
5. 选择分支（通常是 `main`）
6. 点击 **导入项目**

#### 步骤 3：配置项目

1. 在项目设置中确认：
   - 入口文件：`src/main.py`
   - Python 版本：3.12
   - 依赖文件：`pyproject.toml`

2. 确认 `.coze` 配置正确：
```ini
[project]
entrypoint = "src/main.py"
requires = ["python-3.12"]

[deploy]
build = ["bash", "scripts/setup.sh"]
run = ["bash", "scripts/http_run.sh", "-p 5000"]
```

#### 步骤 4：部署上线

1. 点击 **构建** 按钮
2. 等待依赖安装完成
3. 点击 **部署**
4. 选择环境（测试/生产）
5. 等待部署完成

---

### 方式二：直接上传代码

#### 步骤 1：打包项目

```bash
# 在项目根目录
zip -r douyin-video-workflow.zip \
  .coze \
  pyproject.toml \
  uv.lock \
  AGENTS.md \
  config/ \
  src/ \
  scripts/
```

#### 步骤 2：在 Coze 平台上传

1. 登录 [Coze 平台](https://www.coze.cn)
2. 进入 **工作空间** → **新建项目**
3. 选择 **上传代码包**
4. 上传 `douyin-video-workflow.zip`
5. 点击 **确认上传**

#### 步骤 3：配置和部署

同方式一的步骤 3-4

---

## 三、部署后获取 workflow_id

部署成功后，在项目详情页可以看到：

```
项目信息
├── 项目名称: douyin-video-workflow
├── workflow_id: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
├── API 地址: https://api.coze.cn/v1/workflow/xxxxxxxx
└── 状态: 运行中
```

**workflow_id** 就是你的工作流唯一标识符。

---

## 四、调用工作流

### 通过 API 调用

```bash
curl -X POST "https://api.coze.cn/v1/workflow/run" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "workflow_id": "YOUR_WORKFLOW_ID",
    "parameters": {
      "product": {
        "title": "大码显瘦连衣裙",
        "selling_points": "遮肚显瘦，弹力舒适，百搭时尚",
        "price": "89元",
        "style_preference": "时尚简约"
      },
      "batch_mode": false
    }
  }'
```

### 在 Bot 中引用

1. 创建或编辑一个 Bot
2. 在 **技能** 或 **工作流** 配置中
3. 点击 **添加工作流**
4. 选择你部署的工作流
5. 配置输入输出参数映射

---

## 五、常见问题

### Q1: 上传失败，提示依赖安装错误？

**解决方案**：
- 确保 `pyproject.toml` 格式正确
- 检查 Python 版本是否为 3.12
- 尝试在本地先运行 `uv sync` 确认依赖可安装

### Q2: 部署后无法运行？

**解决方案**：
- 检查入口文件是否为 `src/main.py`
- 确认 `.coze` 配置文件格式正确
- 查看部署日志定位具体错误

### Q3: 技能调用失败？

**解决方案**：
- 确保已在 Coze 平台开通所需技能：
  - 大语言模型 (LLM)
  - 图像生成
  - 音频 (TTS)
  - 视频生成
  - 视频编辑
- 检查技能配额是否充足

### Q4: 视频生成超时？

**解决方案**：
- 视频生成通常需要 1-3 分钟
- 在项目设置中调整超时时间
- 可以考虑将视频生成改为异步模式

---

## 六、完整代码备份

如果需要完整的源代码，请查看以下文件：

1. **状态定义**: `src/graphs/state.py`
2. **主图编排**: `src/graphs/graph.py`
3. **脚本节点**: `src/graphs/nodes/script_gen_node.py`
4. **图片节点**: `src/graphs/nodes/image_gen_node.py`
5. **配音节点**: `src/graphs/nodes/audio_gen_node.py`
6. **视频节点**: `src/graphs/nodes/video_compose_node.py`
7. **LLM配置**: `config/script_gen_llm_cfg.json`

---

## 七、联系支持

如有其他问题，可以：
- 查看 [Coze 平台官方文档](https://www.coze.cn/docs)
- 联系 Coze 平台客服
- 在项目 Issues 中反馈问题
