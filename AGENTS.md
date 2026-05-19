## 项目概述
- **名称**: 抖音带货短视频生成工作流
- **功能**: 根据商品信息自动生成抖音带货短视频，包括脚本创作、图片生成、配音合成、视频整合全流程

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| script_gen | `nodes/script_gen_node.py` | agent | 根据商品信息生成带货脚本文案 | - | `config/script_gen_llm_cfg.json` |
| image_gen | `nodes/image_gen_node.py` | task | 根据脚本场景生成商品展示图片 | - | - |
| audio_gen | `nodes/audio_gen_node.py` | task | 将脚本文案转换为配音音频 | - | - |
| video_compose | `nodes/video_compose_node.py` | task | 将图片和音频合成为最终视频 | - | - |
| batch_check | `nodes/batch_process_node.py` | condition | 判断是否为批量模式 | "批量处理"/"单个处理" | - |
| batch_process | `nodes/batch_process_node.py` | task | 批量处理多个商品 | - | - |

**类型说明**: task(任务节点) / agent(大模型节点) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单
| 子图名 | 文件位置 | 功能描述 | 被调用节点 |
|-------|---------|------|---------|
| single_product_graph | `graphs/loop_graph.py` | 处理单个商品的完整流程 | 批量处理节点 |

## 技能使用
- **script_gen节点**: 使用大语言模型(LLM)技能，调用 `doubao-seed-1-8-251228` 模型生成带货脚本
- **image_gen节点**: 使用图像生成技能，调用 `doubao-seedream-5-0-260128` 模型生成商品展示图片
- **audio_gen节点**: 使用音频(TTS)技能，调用 `zh_female_mizai_saturn_bigtts` 声音生成配音
- **video_compose节点**: 使用视频生成技能 + 视频编辑技能，将图片转换为视频并合成

## 工作流数据流
```
输入: 商品信息(标题、卖点、价格、画面风格)
  ↓
script_gen: 生成脚本文案 + 场景描述
  ↓
┌─────────────────┬─────────────────┐
│   image_gen     │    audio_gen    │ (并行执行)
│  生成商品图片    │   生成配音音频   │
└─────────────────┴─────────────────┘
  ↓
video_compose: 合成最终视频
  ↓
输出: 视频URL、脚本、图片URLs、音频URL
```

## 使用示例
```python
# 输入参数示例
{
    "product": {
        "title": "大码显瘦连衣裙",
        "selling_points": "遮肚显瘦，弹力舒适，百搭时尚，适合120-180斤",
        "price": "89元",
        "style_preference": "时尚简约"
    },
    "batch_mode": false
}

# 输出结果示例
{
    "video_url": "https://...",
    "script": "胖妹妹们是不是总愁买不到合身的裙子...",
    "image_urls": ["https://...", "https://..."],
    "audio_url": "https://..."
}
```

## 支持的商品类型
- **大码女装**: 自动强调遮肉显瘦、版型友好、自信美丽
- **平价女装**: 自动强调超高性价比、百搭实用、品质保证
