from fastapi import FastAPI, Query
from pydantic import BaseModel, Field
from typing import List, Optional
import uvicorn
from fastapi.middleware.cors import CORSMiddleware

# 初始化 FastAPI 应用
app = FastAPI(
    title="AI Apps Service",
    description="提供 AI 应用列表数据的 API 服务",
    version="1.0.0"
)

# 新增：配置跨域（解决前端跨域拦截）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境允许所有源，生产环境替换为前端实际域名
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有请求方法
    allow_headers=["*"],  # 允许所有请求头
)


# --- 1. 定义数据模型 (Pydantic) ---
class AppItem(BaseModel):
    id: int
    title: str
    description: str
    tag: str
    icon: str
    iconBg: str
    tagColor: str
    showAction: bool
    stage: str
    redirect_url: Optional[str] = None  # 新增：跳转地址


# --- 2. 准备数据源 ---
raw_apps_data = [
    {
        "id": 1,
        "title": "课程大纲",
        "description": "根据学科、年级、课时自动生成结构化课程大纲，支持一键导出教案。",
        "tag": "CHATFLOW",
        "icon": "FileText",
        "iconBg": "bg-yellow-500",
        "tagColor": "bg-blue-50 text-blue-600",
        "showAction": False,
        "stage": "教学前",
        "redirect_url": "/modules/course-outline"  # 大纲模块专属地址
    },
    {
        "id": 2,
        "title": "实时答疑",
        "description": "7×24 小时智能答疑，支持知识点解析、例题讲解、步骤推导，实时响应学生提问。",
        "tag": "CHATFLOW",
        "icon": "BrainCircuit",
        "iconBg": "bg-orange-500",
        "tagColor": "bg-blue-50 text-blue-600",
        "showAction": False,
        "stage": "教学中",
        "redirect_url": "/modules/qa"
    },
    {
        "id": 3,
        "title": "专业辅导",
        "description": "根据学生学情定制辅导方案，薄弱点智能诊断，提供针对性讲解与练习。",
        "tag": "工作流",
        "icon": "ScanFace",
        "iconBg": "bg-purple-500",
        "tagColor": "bg-green-50 text-green-600",
        "showAction": False,
        "stage": "教学中",
        "redirect_url": "/modules/tutoring"
    },
    {
        "id": 4,
        "title": "知识点讲解",
        "description": "输入任意知识点，自动生成通俗、系统、带例题的深度讲解，支持多维度理解。",
        "tag": "CHATFLOW",
        "icon": "Microscope",
        "iconBg": "bg-blue-600",
        "tagColor": "bg-blue-50 text-blue-600",
        "showAction": False,
        "stage": "教学中",
        "redirect_url": "/modules/knowledge-point"
    },
    {
        "id": 5,
        "title": "课件制作辅助",
        "description": "自动生成课件内容、结构、配图建议，支持一键生成 PPT 大纲与讲稿。",
        "tag": "CHATFLOW",
        "icon": "MessageCircle",
        "iconBg": "bg-teal-500",
        "tagColor": "bg-blue-50 text-blue-600",
        "showAction": True,
        "stage": "教学前",
        "redirect_url": "/modules/ppt-assistant"
    },
    {
        "id": 6,
        "title": "作业批改与评分",
        "description": "自动批改客观题与主观题，给出评分、评语、错误分析，减轻老师批改负担。",
        "tag": "工作流",
        "icon": "PenTool",
        "iconBg": "bg-red-500",
        "tagColor": "bg-green-50 text-green-600",
        "showAction": False,
        "stage": "教学后",
        "redirect_url": "/modules/grading"
    },
    {
        "id": 7,
        "title": "个性学习规划",
        "description": "根据课程进度与学生水平，自动生成学习资料、重点标注、课前小测。",
        "tag": "工作流",
        "icon": "FileCheck",
        "iconBg": "bg-indigo-500",
        "tagColor": "bg-green-50 text-green-600",
        "showAction": False,
        "stage": "教学前",
        "redirect_url": "/modules/prep"
    },
    {
        "id": 8,
        "title": "智能出卷",
        "description": "按知识点、难度、题型自动生成试卷，支持单元测、月考、期末考一键生成。",
        "tag": "工作流",
        "icon": "Headset",
        "iconBg": "bg-cyan-500",
        "tagColor": "bg-green-50 text-green-600",
        "showAction": False,
        "stage": "教学后",
        "redirect_url": "/modules/paper-generator"
    },
    {
        "id": 9,
        "title": "课堂互动",
        "description": "自动发起投票、小测验、分组讨论任务，增强课堂互动效果。",
        "tag": "工作流",
        "icon": "Users",
        "iconBg": "bg-pink-500",
        "tagColor": "bg-green-50 text-green-600",
        "showAction": False,
        "stage": "教学中",
        "redirect_url": "/modules/classroom"
    },
    {
        "id": 10,
        "title": "错题本",
        "description": "记录错题，根据错因推荐练习与学习资料，针对性提升。",
        "tag": "CHATFLOW",
        "icon": "BookOpen",
        "iconBg": "bg-lime-500",
        "tagColor": "bg-blue-50 text-blue-600",
        "showAction": False,
        "stage": "教学后",
        "redirect_url": "/modules/mistake-book"
    },
]


# --- 3. 定义路由 ---
@app.get("/apps", response_model=List[AppItem], summary="获取应用列表")
@app.post("/apps", response_model=List[AppItem], summary="获取应用列表 (POST)")
async def get_apps(
    tag_filter: Optional[str] = Query(None, description="可选：根据标签筛选，例如 'CHATFLOW' 或 '工作流'"),
    stage_filter: Optional[str] = Query(None, description="可选：根据教学阶段筛选，例如 '教学前' / '教学中' / '教学后'")
):
    """
    同时支持 GET 和 POST 请求获取应用数据。
    新增 stage_filter 支持按教学阶段筛选。
    """
    result = raw_apps_data

    if tag_filter:
        result = [app for app in result if app["tag"] == tag_filter]

    if stage_filter:
        result = [app for app in result if app["stage"] == stage_filter]

    return result


# --- 新增：大纲生成模块的入口路由 ---
@app.get("/course-outline", summary="课程大纲生成页面/接口入口")
@app.post("/course-outline",summary="课程大纲生成页面/接口入口")
async def course_outline_page():
    """
    这里可以返回大纲生成的前端页面，或者直接返回一个简单的欢迎信息（后续对接前端页面）
    """
    return {
        "status": "success",
        "module": "课程大纲生成",
        "message": "欢迎使用课程大纲生成模块，请通过前端页面提交学科、年级、课时信息"
    }

@app.get("/qa", summary="实时答疑模块入口")
async def qa_page():
    return {"status": "success", "module": "实时答疑", "message": "实时答疑模块已加载"}

@app.get("/tutoring", summary="专业辅导模块入口")
async def tutoring_page():
    return {"status": "success", "module": "专业辅导", "message": "专业辅导模块已加载"}

@app.get("/knowledge-point", summary="知识点讲解模块入口")
async def knowledge_point_page():
    return {"status": "success", "module": "知识点讲解", "message": "知识点讲解模块已加载"}

@app.get("/ppt-assistant", summary="课件制作辅助模块入口")
async def ppt_assistant_page():
    return {"status": "success", "module": "课件制作辅助", "message": "课件制作辅助模块已加载"}

@app.get("/grading", summary="作业批改与评分模块入口")
async def grading_page():
    return {"status": "success", "module": "作业批改与评分", "message": "作业批改与评分模块已加载"}

@app.get("/prep", summary="个性化预习内容模块入口")
async def prep_page():
    return {"status": "success", "module": "个性学习规划", "message": "个性化学习内容模块已加载"}

@app.get("/paper-generator", summary="智能出卷模块入口")
async def paper_generator_page():
    return {"status": "success", "module": "智能出卷", "message": "智能出卷模块已加载"}

@app.get("/classroom", summary="课堂互动模块入口")
async def classroom_page():
    return {"status": "success", "module": "课堂互动", "message": "课堂互动模块已加载"}

@app.get("/mistake-book", summary="错题本模块入口")
async def mistake_book_page():
    return {"status": "success", "module": "错题本", "message": "错题本模块已加载"}

# --- 4. 启动入口 ---
if __name__ == "__main__":
    uvicorn.run("eduagent:app", host="0.0.0.0", port=9999, reload=True)