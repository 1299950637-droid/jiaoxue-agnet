"""
知识点讲解智能体组件
"""
from langchain.messages import HumanMessage, SystemMessage
from ...core.llm import get_chat_model, get_chat_model_name
from ...core.logging import get_logger

logger = get_logger(__name__)

# 加载环境变量
model_name = get_chat_model_name()

# 延迟初始化 LLM
llm = None
USE_SIMULATION = False  # 默认关闭模拟模式，优先使用真实LLM

def init_llm():
    """延迟初始化LLM"""
    global llm, USE_SIMULATION
    if llm is not None:
        return
    
    try:
        llm_instance = get_chat_model()
        llm = llm_instance
        USE_SIMULATION = bool(getattr(llm_instance, "is_simulated", False))
        logger.bind(model=model_name, is_simulated=USE_SIMULATION).info("explainer_llm_ready")
    except Exception as e:
        USE_SIMULATION = True
        logger.bind(error=str(e)).warning("explainer_simulation_enabled")

from .prompts import EXPLAINER_SYSTEM_PROMPT, EXAMPLE_GENERATION_PROMPT, PRACTICE_GENERATION_PROMPT

def create_explainer_agent():
    """
    创建知识点讲解智能体
    负责用通俗易懂的语言讲解知识点，并提供实例引导
    """
    def explainer_agent(input_data):
        global USE_SIMULATION
        init_llm()
        
        question = input_data.get("question", "")
        knowledge_point = input_data.get("knowledge_point", "")
        difficulty = input_data.get("difficulty", "intermediate")
        
        # 模拟模式 - 提供预设的讲解内容
        if USE_SIMULATION:
            result = generate_simulation_response(question, knowledge_point, difficulty)
            result.update({"provider": "fake", "is_simulated": True})
            return result
        
        # 真实LLM模式
        user_prompt = f"""
请讲解以下知识点：
知识点: {knowledge_point or question}
难度级别: {difficulty}

请按照以下结构进行讲解：
1. 核心概念：用通俗易懂的语言解释
2. 生活实例：举一个贴近生活的例子
3. 关键要点：列出需要记住的重点
4. 互动提问：提出一个问题检验理解

开始讲解吧！
"""
        
        logger.bind(question_length=len(question)).info("explainer_llm_call")
        try:
            response = llm.invoke([
                SystemMessage(content=EXPLAINER_SYSTEM_PROMPT),
                HumanMessage(content=user_prompt)
            ])
            logger.bind(response_length=len(response.content)).info("explainer_llm_success")
        except Exception as llm_error:
            logger.bind(error=str(llm_error)).warning("explainer_llm_failed")
            # 降级到模拟模式
            USE_SIMULATION = True
            result = generate_simulation_response(question, knowledge_point, difficulty)
            result.update({"provider": "fallback", "is_simulated": True})
            return result
        
        return {
            "success": True,
            "explanation": response.content,
            "type": "explanation",
            "difficulty": difficulty
        }
    
    return explainer_agent

def generate_simulation_response(question, knowledge_point, difficulty):
    """生成模拟响应"""
    topic = knowledge_point or question
    topic_lower = topic.lower()
    
    # 物理相关
    if "牛顿" in topic_lower or "定律" in topic_lower:
        return generate_newton_explanation(difficulty)
    elif "力" in topic_lower or "运动" in topic_lower:
        return generate_force_explanation(difficulty)
    elif "能量" in topic_lower or "功" in topic_lower:
        return generate_energy_explanation(difficulty)
    elif "光" in topic_lower or "折射" in topic_lower or "反射" in topic_lower:
        return generate_light_explanation(difficulty)
    
    # 数学相关
    elif "勾股" in topic_lower or "直角三角形" in topic_lower:
        return generate_pythagorean_explanation(difficulty)
    elif "方程" in topic_lower or "一元二次" in topic_lower:
        return generate_equation_explanation(difficulty)
    elif "函数" in topic_lower:
        return generate_function_explanation(difficulty)
    elif "概率" in topic_lower or "统计" in topic_lower:
        return generate_probability_explanation(difficulty)
    
    # 化学相关
    elif "原子" in topic_lower or "分子" in topic_lower:
        return generate_atom_explanation(difficulty)
    elif "化学反应" in topic_lower:
        return generate_reaction_explanation(difficulty)
    elif "元素" in topic_lower or "周期表" in topic_lower:
        return generate_element_explanation(difficulty)
    
    # 生物相关
    elif "细胞" in topic_lower:
        return generate_cell_explanation(difficulty)
    elif "光合作用" in topic_lower:
        return generate_photosynthesis_explanation(difficulty)
    elif "DNA" in topic_lower or "基因" in topic_lower:
        return generate_dna_explanation(difficulty)
    
    # 默认响应
    else:
        return generate_default_explanation(topic, difficulty)

def generate_newton_explanation(difficulty):
    """牛顿定律讲解"""
    if difficulty == "beginner":
        return {
            "success": True,
            "explanation": """
【核心概念】
牛顿第二定律说的是：**力能让物体加速**。简单来说，你推一个东西越用力，它跑得就越快！

【生活实例】
想象一下：
- 你轻轻推一下小皮球，它会慢慢滚走
- 你用力踢一脚足球，它会飞得很远

这就是因为力越大，加速度越大！

【关键要点】
- 力（F）= 质量（m）× 加速度（a）
- 质量越大的物体，需要更大的力才能推动

【互动提问】
如果一个大人和一个小孩一起推同一个箱子，谁推得更快呢？为什么？
""",
            "type": "explanation",
            "difficulty": "beginner"
        }
    elif difficulty == "advanced":
        return {
            "success": True,
            "explanation": """
【核心概念】
牛顿第二定律（F=ma）描述了力、质量和加速度之间的关系。更准确的表述是：物体的加速度与作用在其上的合外力成正比，与物体的质量成反比。

【深入解释】
- 矢量性：力和加速度都是矢量，方向相同
- 适用范围：宏观、低速物体
- 微分形式：F = dp/dt（动量变化率）

【实例分析】
火箭发射时，燃料燃烧产生巨大推力（F），火箭质量（m）随着燃料消耗逐渐减小，根据F=ma，加速度（a）会不断增大，最终达到逃逸速度。

【数学推导】
由动量定理：dp = Fdt
p = mv，所以 dp = vdm + mdv
当质量变化可忽略时，dp ≈ mdv
因此 F = mdv/dt = ma

【互动提问】
如何用牛顿第二定律解释为什么汽车刹车时乘客会向前倾？
""",
            "type": "explanation",
            "difficulty": "advanced"
        }
    else:
        return {
            "success": True,
            "explanation": """
【核心概念】
牛顿第二定律是经典力学的基石，公式是 **F = ma**，也就是力等于质量乘以加速度。

【生活实例】
- 同样的力气推自行车和推汽车，自行车会跑得更快，因为它质量小
- 赛车为什么能加速那么快？因为它马力大（F大）而且车身轻（m小）

【关键要点】
1. 力是改变物体运动状态的原因
2. 加速度的方向和力的方向相同
3. 质量是物体惯性的量度

【互动提问】
如果用同样的力推一个空购物车和一个装满东西的购物车，哪个更容易推动？这体现了什么物理原理？
""",
            "type": "explanation",
            "difficulty": "intermediate"
        }

def generate_pythagorean_explanation(difficulty):
    """勾股定理讲解"""
    if difficulty == "beginner":
        return {
            "success": True,
            "explanation": """
【核心概念】
勾股定理说的是：在直角三角形中，**两条直角边的平方和等于斜边的平方**。

【生活实例】
想象一个梯子靠在墙上：
- 梯子底部离墙3米（一条直角边）
- 梯子顶部离地面4米（另一条直角边）
- 梯子本身长5米（斜边）

因为 3² + 4² = 9 + 16 = 25 = 5²！

【关键要点】
- 只适用于直角三角形
- 公式：a² + b² = c²

【互动提问】
如果一个直角三角形的两条直角边分别是5和12，那么斜边是多长呢？
""",
            "type": "explanation",
            "difficulty": "beginner"
        }
    else:
        return {
            "success": True,
            "explanation": """
【核心概念】
勾股定理是几何学中的重要定理：直角三角形两直角边的平方和等于斜边的平方，即 a² + b² = c²。

【生活实例】
建筑工人在盖房子时，用勾股定理来确保墙角是直角。他们会在地上量出3米、4米、5米的距离，形成一个直角三角形。

【扩展知识】
- 逆定理：如果三角形三边满足a² + b² = c²，则它是直角三角形
- 勾股数：像(3,4,5)、(5,12,13)这样的整数组合

【互动提问】
如何用勾股定理证明一个三角形是不是直角三角形？请举例说明。
""",
            "type": "explanation",
            "difficulty": difficulty
        }

def generate_force_explanation(difficulty):
    """力的概念讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
力是物体之间的相互作用，能使物体发生形变或改变运动状态。

【生活实例】
- 你推桌子，桌子会移动（改变运动状态）
- 你捏橡皮泥，橡皮泥会变形（发生形变）

【关键要点】
- 力的三要素：大小、方向、作用点
- 力是矢量，有方向
- 单位是牛顿（N）

【互动提问】
如果两个人同时推一个箱子，一个向左推，一个向右推，箱子会怎么动？为什么？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_energy_explanation(difficulty):
    """能量概念讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
能量是物体做功的能力，常见的形式有动能、势能、热能等。

【生活实例】
- 运动的汽车有动能，可以撞坏东西
- 高处的石头有重力势能，掉下来会砸出坑
- 燃烧的火把化学能变成热能和光能

【关键要点】
- 能量守恒定律：能量不会凭空产生或消失，只会转化
- 动能：运动的物体具有的能量
- 势能：被举高或发生弹性形变的物体具有的能量

【互动提问】
从滑梯上滑下来时，能量是怎么变化的？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_light_explanation(difficulty):
    """光的折射反射讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
光在均匀介质中沿直线传播，遇到界面时会发生反射和折射。

【生活实例】
- 镜子里的像就是光的反射
- 筷子在水中看起来弯了，是因为光的折射
- 彩虹是阳光在水滴中折射和反射形成的

【关键要点】
- 反射定律：入射角等于反射角
- 折射定律：光从一种介质进入另一种介质时会改变方向
- 光速在真空中约为3×10⁸米/秒

【互动提问】
为什么我们能看到月亮？月亮本身会发光吗？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_equation_explanation(difficulty):
    """一元二次方程讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
一元二次方程是含有一个未知数，且未知数最高次数是2的方程，一般形式是 ax² + bx + c = 0。

【生活实例】
比如计算一个正方形的边长：如果正方形面积是25平方厘米，求边长x，就可以列方程 x² = 25，解得x=5。

【关键要点】
- 求根公式：x = [-b ± √(b²-4ac)] / 2a
- 判别式Δ = b²-4ac决定方程有几个实根
- Δ>0：两个不同实根；Δ=0：一个实根；Δ<0：无实根

【互动提问】
方程 x² - 5x + 6 = 0 的解是什么？请用两种方法求解。
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_function_explanation(difficulty):
    """函数概念讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
函数是一种对应关系：对于每个输入值x，都有唯一的输出值y。可以记作 y = f(x)。

【生活实例】
- 买苹果：单价是5元/斤，买x斤需要花y=5x元
- 温度计：温度随时间变化，T(t)表示t时刻的温度

【关键要点】
- 定义域：x的取值范围
- 值域：y的取值范围
- 常见函数：一次函数、二次函数、反比例函数

【互动提问】
如果f(x) = 2x + 3，那么f(5)等于多少？这个函数的图像是什么样的？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_probability_explanation(difficulty):
    """概率统计讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
概率是衡量某个事件发生可能性的数值，范围在0到1之间。

【生活实例】
- 抛硬币：正面朝上的概率是1/2
- 掷骰子：掷出6的概率是1/6
- 天气预报：明天有80%的概率下雨

【关键要点】
- 概率=有利结果数/总结果数
- 必然事件概率为1，不可能事件概率为0
- 互斥事件：两个事件不能同时发生

【互动提问】
从一副扑克牌中随机抽一张，抽到红桃的概率是多少？抽到A的概率呢？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_atom_explanation(difficulty):
    """原子结构讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
原子是构成物质的基本单位，由原子核和核外电子组成。

【生活实例】
如果把原子比作一个足球场，原子核就是场中央的一颗小石子，电子则像远处飞舞的尘埃。

【关键要点】
- 原子核带正电，由质子和中子组成
- 电子带负电，绕原子核运动
- 质子数决定元素种类

【互动提问】
为什么原子整体是电中性的？如果原子失去电子会变成什么？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_reaction_explanation(difficulty):
    """化学反应讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
化学反应是物质发生变化，生成新物质的过程。

【生活实例】
- 铁生锈：铁和空气中的氧气、水反应生成铁锈
- 燃烧：燃料和氧气反应，产生热量和光
- 消化：食物在体内发生化学变化，被分解吸收

【关键要点】
- 化学反应前后元素种类不变
- 质量守恒定律：反应前后总质量不变
- 化学反应需要一定条件（如温度、催化剂）

【互动提问】
为什么蜡烛燃烧后会变短？消失的部分去哪里了？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_element_explanation(difficulty):
    """元素周期表讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
元素周期表是按原子序数排列的元素列表，反映了元素的周期性规律。

【生活实例】
- 第一周期只有氢和氦两种元素
- 同一族的元素化学性质相似（如锂、钠、钾都很活泼）
- 从左到右，元素从金属性逐渐变为非金属性

【关键要点】
- 周期：横排，共7个周期
- 族：竖排，共18个族
- 原子序数=质子数=核电荷数

【互动提问】
氧元素在周期表中位于第几周期？第几族？它有几个质子？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_cell_explanation(difficulty):
    """细胞结构讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
细胞是生物体结构和功能的基本单位，分为植物细胞和动物细胞。

【生活实例】
- 人体由大约37万亿个细胞组成
- 植物细胞有细胞壁，像一个小盒子
- 动物细胞没有细胞壁，形状更灵活

【关键要点】
- 细胞膜：控制物质进出
- 细胞核：储存遗传信息
- 线粒体：细胞的"动力工厂"

【互动提问】
植物细胞和动物细胞有什么主要区别？为什么植物细胞有叶绿体而动物细胞没有？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_photosynthesis_explanation(difficulty):
    """光合作用讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
光合作用是植物利用光能将二氧化碳和水转化为葡萄糖和氧气的过程。

【生活实例】
- 植物在阳光下生长
- 森林被称为"地球之肺"，因为它们产生大量氧气
- 没有光合作用，地球上几乎所有生命都无法生存

【关键要点】
- 反应式：6CO₂ + 6H₂O + 光能 → C₆H₁₂O₆ + 6O₂
- 主要场所：叶绿体
- 分为光反应和暗反应两个阶段

【互动提问】
为什么植物在黑暗中也能存活一段时间？但不能长久存活？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_dna_explanation(difficulty):
    """DNA讲解"""
    return {
        "success": True,
        "explanation": """
【核心概念】
DNA是脱氧核糖核酸，是储存遗传信息的物质，呈双螺旋结构。

【生活实例】
- 每个人的DNA都是独一无二的（除了同卵双胞胎）
- DNA就像一本指导手册，告诉细胞如何工作
- 亲子鉴定就是通过比对DNA来确认亲缘关系

【关键要点】
- 由四种碱基组成：A、T、C、G
- A与T配对，C与G配对
- DNA复制时遵循碱基互补配对原则

【互动提问】
为什么DNA被称为"遗传物质"？它是如何传递遗传信息的？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

def generate_default_explanation(topic, difficulty):
    """默认讲解"""
    return {
        "success": True,
        "explanation": f"""
【核心概念】
关于"{topic}"这个知识点，它是一个很重要的学习内容。

【简单解释】
{topic}涉及到很多方面的知识，理解它需要我们从基础概念开始，逐步深入。

【学习建议】
1. 先了解基本定义和概念
2. 寻找生活中的相关例子
3. 多做练习巩固理解

【互动提问】
你对"{topic}"最想了解哪个方面呢？或者你有什么具体的问题吗？
""",
        "type": "explanation",
        "difficulty": difficulty
    }

# 知识点讲解智能体实例
explainer_agent = create_explainer_agent()
