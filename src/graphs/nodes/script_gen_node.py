"""
脚本生成节点 - 使用LLM生成抖音带货短视频脚本
"""
import os
import json
import logging
from jinja2 import Template
from typing import Dict, Any, List

from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage

from graphs.state import ScriptGenInput, ScriptGenOutput


logger = logging.getLogger(__name__)


def script_gen_node(
    state: ScriptGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ScriptGenOutput:
    """
    title: 脚本生成节点
    desc: 根据商品信息使用大模型生成抖音带货短视频脚本，包含场景描述和对应的AI生图提示词
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件 - 从 metadata 中获取配置路径
    metadata = config.get("metadata", {})
    cfg_path = metadata.get("llm_cfg")
    if not cfg_path:
        raise ValueError("缺少 llm_cfg 配置路径")
    
    full_cfg_path = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), cfg_path)
    
    with open(full_cfg_path, "r", encoding="utf-8") as f:
        llm_config_data = json.load(f)
    
    llm_config = llm_config_data.get("config", {})
    sp = llm_config_data.get("sp", "")
    up = llm_config_data.get("up", "")
    
    # 使用Jinja2渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        title=state.product.title,
        selling_points=state.product.selling_points,
        price=state.product.price,
        style_preference=state.product.style_preference
    )
    
    # 初始化LLM客户端
    client = LLMClient(ctx=ctx)
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用大模型
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.8),
        max_completion_tokens=llm_config.get("max_completion_tokens", 4096)
    )
    
    # 处理响应
    response_content = response.content
    if isinstance(response_content, list):
        text_parts = []
        for item in response_content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
            elif isinstance(item, str):
                text_parts.append(item)
        response_content = " ".join(text_parts)
    
    # 清理响应内容（移除可能的Markdown标记）
    content = response_content.strip()
    if content.startswith("```"):
        lines = content.split("\n")
        content = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
    
    # 解析JSON
    try:
        script_data = json.loads(content)
    except json.JSONDecodeError as e:
        logger.error(f"JSON解析失败: {e}, 原始内容: {content[:500]}")
        raise ValueError(f"脚本生成失败，无法解析JSON: {e}")
    
    # 提取脚本和场景
    script = script_data.get("script", "")
    script_scenes = script_data.get("script_scenes", [])
    
    if not script or not script_scenes:
        raise ValueError("脚本生成失败，缺少必要字段")
    
    logger.info(f"脚本生成成功，共 {len(script_scenes)} 个场景")
    
    return ScriptGenOutput(
        script=script,
        script_scenes=script_scenes
    )
