from datetime import date

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState, DateInfoState, DBInfoState
from langgraph.runtime import Runtime
import yaml
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.llm import llm
from app.agent.state import DataAgentState, TableInfoState
from app.prompt.prompt_loader import load_prompt
from app.core.log import logger
from app.repositories.mysql.dw import dw_mysql_repository


async def add_extra_context(state:DataAgentState,runtime: Runtime[DataAgentContext]):
    step = "添加额外上下文信息"
    writer = runtime.stream_writer
    writer({"type": "progress", "step": step, "status": "running"})

    try:
        dw_mysql_repository = runtime.context["dw_mysql_repository"]

        today = date.today()
        date_str = today.strftime("%Y-%m-%d")

        weekday = today.strftime("%A")
        quarter = f"Q{(today.month - 1) // 3 + 1}"
        date_info = DateInfoState(date=date_str, weekday=weekday, quarter=quarter)

        db = await dw_mysql_repository.get_db_info()
        db_info = DBInfoState(**db)
        logger.info(f"数据库信息：{db}")

        writer({"type": "progress", "step": step, "status": "success"})
        return {"date_info": date_info, "db_info": db_info}
    except Exception as e:
        logger.error(f"{step}失败: {e}")
        writer({"type": "progress", "step": step, "status": "error"})
        raise
