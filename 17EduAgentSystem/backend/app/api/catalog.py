"""
应用目录 API 模块

本模块提供应用目录的 API 接口，供前端 Vue 发现页面使用。

核心功能：
1. 定义应用目录数据结构（AppItem）
2. 提供应用列表查询接口
3. 支持双版本路由（标准路由和 Legacy 路由）

应用目录包含系统中所有可用的功能模块，按教学阶段分类：
- 教学前：课程大纲、课件制作辅助、个性学习规划
- 教学中：实时答疑、专业辅导、知识点讲解、课堂互动
- 教学后：作业批改与评分、智能出卷、错题本
"""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

# 导入响应格式化工具
from ..schemas.common import success_response


# 创建标准路由（v1 版本），前缀为 /apps，标签为 "应用目录"
router = APIRouter(prefix="/apps", tags=["应用目录"])
# 创建 Legacy 路由（兼容旧前端），无前缀，标签为 "应用目录"
legacy_router = APIRouter(tags=["应用目录"])


class AppItem(BaseModel):
    """
    应用项数据模型

    定义了前端展示应用卡片所需的所有字段。

    Fields:
        id: 应用唯一标识
        title: 应用名称
        description: 应用描述
        tag: 应用类型标签（AGENT/工具/工作流）
        icon: 图标名称（Lucide 图标库）
        iconBg: 图标背景颜色类名
        tagColor: 标签颜色类名
        showAction: 是否显示操作按钮
        stage: 教学阶段（教学前/教学中/教学后/其他）
        redirect_url: 跳转 URL
    """

    id: int
    title: str
    description: str
    tag: str
    icon: str
    iconBg: str
    tagColor: str
    showAction: bool
    stage: Literal["教学前", "教学中", "教学后", "其他"]
    redirect_url: str


# 应用目录数据（硬编码）
# 包含系统中所有可用的功能模块，按教学阶段分类
APP_CATALOG = [
    # 教学前模块
    AppItem(
        id=1,
        title="课程大纲",
        description="根据学科、年级和课程目标生成结构化教学大纲。",
        tag="AGENT",
        icon="FileText",
        iconBg="bg-yellow-500",
        tagColor="bg-blue-50 text-blue-600",
        showAction=True,
        stage="教学前",
        redirect_url="/modules/course-outline",
    ),
    AppItem(
        id=5,
        title="课件制作辅助",
        description="生成课件结构、教学内容、配图建议和讲稿。",
        tag="工具",
        icon="MessageCircle",
        iconBg="bg-teal-500",
        tagColor="bg-blue-50 text-blue-600",
        showAction=True,
        stage="教学前",
        redirect_url="/modules/ppt-assistant",
    ),
    AppItem(
        id=7,
        title="个性学习规划",
        description="根据学习周期、学科和薄弱点制定动态学习计划。",
        tag="AGENT",
        icon="FileCheck",
        iconBg="bg-indigo-500",
        tagColor="bg-green-50 text-green-600",
        showAction=True,
        stage="教学前",
        redirect_url="/modules/prep",
    ),
    # 教学中模块
    AppItem(
        id=2,
        title="实时答疑",
        description="支持知识点解析、例题讲解和多轮学习问答。",
        tag="AGENT",
        icon="BrainCircuit",
        iconBg="bg-orange-500",
        tagColor="bg-blue-50 text-blue-600",
        showAction=True,
        stage="教学中",
        redirect_url="/modules/qa",
    ),
    AppItem(
        id=3,
        title="专业辅导",
        description="根据学生学情提供针对性的辅导建议与练习。",
        tag="AGENT",
        icon="ScanFace",
        iconBg="bg-purple-500",
        tagColor="bg-green-50 text-green-600",
        showAction=True,
        stage="教学中",
        redirect_url="/modules/tutoring",
    ),
    AppItem(
        id=4,
        title="知识点讲解",
        description="按不同难度生成通俗、系统且带示例的知识讲解。",
        tag="AGENT",
        icon="Microscope",
        iconBg="bg-blue-600",
        tagColor="bg-blue-50 text-blue-600",
        showAction=True,
        stage="教学中",
        redirect_url="/modules/knowledge-point",
    ),
    AppItem(
        id=9,
        title="课堂互动",
        description="自动发起投票、小测验、分组讨论任务，增强课堂互动效果。",
        tag="工作流",
        icon="Users",
        iconBg="bg-pink-500",
        tagColor="bg-green-50 text-green-600",
        showAction=True,
        stage="教学中",
        redirect_url="/modules/classroom",
    ),
    # 教学后模块
    AppItem(
        id=6,
        title="作业批改与评分",
        description="辅助评分并生成评语、错误分析和改进建议。",
        tag="工作流",
        icon="PenTool",
        iconBg="bg-red-500",
        tagColor="bg-green-50 text-green-600",
        showAction=True,
        stage="教学后",
        redirect_url="/modules/grading",
    ),
    AppItem(
        id=8,
        title="智能出卷",
        description="按知识点、难度和题量生成试卷、答案与解析。",
        tag="AGENT",
        icon="Headset",
        iconBg="bg-cyan-500",
        tagColor="bg-green-50 text-green-600",
        showAction=True,
        stage="教学后",
        redirect_url="/modules/paper-generator",
    ),
    AppItem(
        id=10,
        title="错题本",
        description="记录错题，根据错因推荐练习与学习资料，针对性提升。",
        tag="AGENT",
        icon="BookOpen",
        iconBg="bg-lime-500",
        tagColor="bg-blue-50 text-blue-600",
        showAction=True,
        stage="教学后",
        redirect_url="/modules/mistake-book",
    ),
]


@router.get("")
@router.post("")
@legacy_router.get("/apps")
@legacy_router.post("/apps")
async def list_apps():
    """
    获取应用列表

    返回系统中所有可用的应用目录数据，供前端展示应用卡片。

    支持的路由：
    - GET/POST /api/v1/apps（标准路由）
    - GET/POST /api/apps（Legacy 路由，兼容旧前端）

    Returns:
        dict: 包含应用列表的标准化响应
    """
    # 将每个 AppItem 转换为字典格式并返回
    return success_response([item.model_dump() for item in APP_CATALOG])