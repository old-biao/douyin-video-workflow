"""
抖音带货短视频生成工作流 - 子图定义
用于批量处理多个商品
"""
import logging
from typing import List

from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import (
    GlobalState,
    SingleProductInput,
    SingleProductOutput,
    ProductInfo,
    ScriptGenInput,
    ScriptGenOutput,
    ImageGenInput,
    ImageGenOutput,
    AudioGenInput,
    AudioGenOutput,
    VideoComposeInput,
    VideoComposeOutput
)
from graphs.nodes.script_gen_node import script_gen_node
from graphs.nodes.image_gen_node import image_gen_node
from graphs.nodes.audio_gen_node import audio_gen_node
from graphs.nodes.video_compose_node import video_compose_node


logger = logging.getLogger(__name__)


# 单个商品处理子图
def build_single_product_graph():
    """构建单个商品处理的子图"""
    builder = StateGraph(
        GlobalState,
        input_schema=SingleProductInput,
        output_schema=SingleProductOutput
    )
    
    # 添加节点
    builder.add_node(
        "script_gen",
        script_gen_node,
        metadata={"type": "agent", "llm_cfg": "config/script_gen_llm_cfg.json"}
    )
    builder.add_node("image_gen", image_gen_node)
    builder.add_node("audio_gen", audio_gen_node)
    builder.add_node("video_compose", video_compose_node)
    
    # 设置入口点
    builder.set_entry_point("script_gen")
    
    # 并行生成图片和配音
    builder.add_edge("script_gen", "image_gen")
    builder.add_edge("script_gen", "audio_gen")
    
    # 汇聚到视频合成
    builder.add_edge(["image_gen", "audio_gen"], "video_compose")
    
    # 结束
    builder.add_edge("video_compose", END)
    
    return builder.compile()


# 编译子图
single_product_graph = build_single_product_graph()
