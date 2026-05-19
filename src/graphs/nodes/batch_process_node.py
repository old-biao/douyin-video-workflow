"""
批量处理节点 - 支持多商品批量生产视频
"""
import logging
from typing import List

from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import (
    BatchCheckInput,
    ProductInfo,
    GraphOutput
)


logger = logging.getLogger(__name__)


def batch_check_node(
    state: BatchCheckInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> str:
    """
    title: 批量检查节点
    desc: 判断是否为批量模式，决定后续流程
    """
    if state.batch_mode:
        return "批量处理"
    else:
        return "单个处理"


def batch_process_node(
    state: dict,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> List[GraphOutput]:
    """
    title: 批量处理节点
    desc: 批量处理多个商品，生成多个视频
    integrations: 子图调用
    """
    ctx = runtime.context
    
    products = state.get("products", [])
    if not products:
        logger.warning("没有商品需要处理")
        return []
    
    logger.info(f"开始批量处理 {len(products)} 个商品")
    
    # 这里应该调用子图来处理每个商品
    # 在主图编排中实现
    
    results = []
    for i, product in enumerate(products):
        logger.info(f"处理第 {i+1}/{len(products)} 个商品")
        # 实际处理在子图中完成
        results.append(GraphOutput())
    
    return results
