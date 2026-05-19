"""
配音生成节点 - 使用TTS生成配音音频
"""
import logging

from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import TTSClient

from graphs.state import AudioGenInput, AudioGenOutput


logger = logging.getLogger(__name__)


def audio_gen_node(
    state: AudioGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AudioGenOutput:
    """
    title: 配音生成节点
    desc: 使用TTS将脚本文案转换为配音音频
    integrations: 音频(TTS)
    """
    ctx = runtime.context
    
    client = TTSClient(ctx=ctx)
    
    # 选择适合带货的女声配音
    # zh_female_mizai_saturn_bigtts - 适合视频配音的女声
    speaker = "zh_female_mizai_saturn_bigtts"
    
    logger.info(f"开始生成配音，文案长度: {len(state.script)} 字符")
    
    try:
        audio_url, audio_size = client.synthesize(
            uid="douyin_video_gen",
            text=state.script,
            speaker=speaker,
            audio_format="mp3",
            sample_rate=24000,
            speech_rate=0,  # 正常语速
            loudness_rate=0  # 正常音量
        )
        
        logger.info(f"配音生成成功，音频大小: {audio_size} bytes")
        
        return AudioGenOutput(audio_url=audio_url)
        
    except Exception as e:
        logger.error(f"配音生成失败: {e}")
        raise RuntimeError(f"配音生成失败: {e}")
