#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
外贸业务员年终总结PPT模板生成器
主色调：蓝色
页数：15页
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import nsmap
from pptx.oxml import parse_xml
from lxml import etree

# Alias for convenience
RgbColor = RGBColor

# 定义颜色方案 - 蓝色主题
COLORS = {
    'primary_dark': RgbColor(0x1A, 0x56, 0x9C),      # 深蓝色 #1A569C
    'primary': RgbColor(0x27, 0x7D, 0xC9),           # 主蓝色 #277DC9
    'primary_light': RgbColor(0x5B, 0xA3, 0xE0),     # 浅蓝色 #5BA3E0
    'accent': RgbColor(0x00, 0xB4, 0xD8),            # 强调蓝 #00B4D8
    'light_blue': RgbColor(0xCA, 0xE9, 0xF5),        # 淡蓝色背景 #CAE9F5
    'white': RgbColor(0xFF, 0xFF, 0xFF),             # 白色
    'dark_text': RgbColor(0x2C, 0x3E, 0x50),         # 深色文字 #2C3E50
    'gray_text': RgbColor(0x7F, 0x8C, 0x8D),         # 灰色文字 #7F8C8D
    'light_gray': RgbColor(0xEC, 0xF0, 0xF1),        # 浅灰背景 #ECF0F1
    'gold': RgbColor(0xF3, 0x9C, 0x12),              # 金色点缀 #F39C12
    'green': RgbColor(0x27, 0xAE, 0x60),             # 绿色 #27AE60
    'red': RgbColor(0xE7, 0x4C, 0x3C),               # 红色 #E74C3C
}

def add_gradient_background(slide, color1, color2):
    """添加渐变背景"""
    background = slide.background
    fill = background.fill
    fill.gradient()
    fill.gradient_angle = 90
    fill.gradient_stops[0].color.rgb = color1
    fill.gradient_stops[1].color.rgb = color2

def add_solid_background(slide, color):
    """添加纯色背景"""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_shape_with_text(slide, shape_type, left, top, width, height, text,
                        fill_color=None, font_size=18, font_bold=False,
                        font_color=None, align=PP_ALIGN.CENTER):
    """添加带文字的形状"""
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)

    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()

    shape.line.fill.background()

    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = font_bold
    p.font.color.rgb = font_color if font_color else COLORS['dark_text']
    p.alignment = align
    tf.paragraphs[0].font.name = '微软雅黑'

    return shape

def add_text_box(slide, left, top, width, height, text, font_size=14,
                 font_bold=False, font_color=None, align=PP_ALIGN.LEFT,
                 line_spacing=1.5):
    """添加文本框"""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = font_bold
    p.font.color.rgb = font_color if font_color else COLORS['dark_text']
    p.alignment = align
    p.font.name = '微软雅黑'
    p.line_spacing = line_spacing
    return txBox

def add_title(slide, text, left=Inches(0.5), top=Inches(0.3),
              font_size=36, font_color=None):
    """添加页面标题"""
    txBox = slide.shapes.add_textbox(left, top, Inches(9), Inches(0.8))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = True
    p.font.color.rgb = font_color if font_color else COLORS['primary_dark']
    p.font.name = '微软雅黑'
    return txBox

def add_subtitle(slide, text, left=Inches(0.5), top=Inches(1.0)):
    """添加副标题"""
    txBox = slide.shapes.add_textbox(left, top, Inches(9), Inches(0.5))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(16)
    p.font.color.rgb = COLORS['gray_text']
    p.font.name = '微软雅黑'
    return txBox

def add_divider_line(slide, left, top, width):
    """添加分隔线"""
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Pt(3))
    line.fill.solid()
    line.fill.fore_color.rgb = COLORS['primary']
    line.line.fill.background()
    return line

def add_bullet_points(slide, left, top, width, height, points, font_size=14):
    """添加项目符号列表"""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True

    for i, point in enumerate(points):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = "• " + point
        p.font.size = Pt(font_size)
        p.font.color.rgb = COLORS['dark_text']
        p.font.name = '微软雅黑'
        p.line_spacing = 1.8

    return txBox

def add_info_card(slide, left, top, width, height, title, value,
                  bg_color=None, title_color=None, value_color=None):
    """添加信息卡片"""
    # 背景矩形
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color if bg_color else COLORS['white']
    card.line.color.rgb = COLORS['primary_light']
    card.line.width = Pt(1)

    # 数值
    value_box = slide.shapes.add_textbox(left, top + Inches(0.2), width, Inches(0.6))
    tf = value_box.text_frame
    p = tf.paragraphs[0]
    p.text = value
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = value_color if value_color else COLORS['primary']
    p.font.name = '微软雅黑'
    p.alignment = PP_ALIGN.CENTER

    # 标题
    title_box = slide.shapes.add_textbox(left, top + Inches(0.7), width, Inches(0.4))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(12)
    p.font.color.rgb = title_color if title_color else COLORS['gray_text']
    p.font.name = '微软雅黑'
    p.alignment = PP_ALIGN.CENTER

    return card

def add_page_number(slide, number, total=15):
    """添加页码"""
    txBox = slide.shapes.add_textbox(Inches(9), Inches(7), Inches(0.8), Inches(0.3))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = f"{number}/{total}"
    p.font.size = Pt(10)
    p.font.color.rgb = COLORS['gray_text']
    p.font.name = '微软雅黑'
    p.alignment = PP_ALIGN.RIGHT

def add_decorative_element(slide, position='top_right'):
    """添加装饰元素"""
    if position == 'top_right':
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(8.5), Inches(-0.5), Inches(2), Inches(2))
        circle.fill.solid()
        circle.fill.fore_color.rgb = COLORS['light_blue']
        circle.line.fill.background()

        circle2 = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9), Inches(0), Inches(1.5), Inches(1.5))
        circle2.fill.solid()
        circle2.fill.fore_color.rgb = COLORS['primary_light']
        circle2.line.fill.background()
    elif position == 'bottom_left':
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(-0.5), Inches(6), Inches(1.5), Inches(1.5))
        circle.fill.solid()
        circle.fill.fore_color.rgb = COLORS['light_blue']
        circle.line.fill.background()

def create_cover_slide(prs):
    """第1页：封面"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # 空白布局
    add_solid_background(slide, COLORS['white'])

    # 左侧蓝色装饰条
    left_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.3), Inches(7.5))
    left_bar.fill.solid()
    left_bar.fill.fore_color.rgb = COLORS['primary']
    left_bar.line.fill.background()

    # 右上角装饰
    add_decorative_element(slide, 'top_right')

    # 主标题
    title = slide.shapes.add_textbox(Inches(1), Inches(2.2), Inches(8), Inches(1.2))
    tf = title.text_frame
    p = tf.paragraphs[0]
    p.text = "外贸业务员年终工作总结"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary_dark']
    p.font.name = '微软雅黑'

    # 副标题
    subtitle = slide.shapes.add_textbox(Inches(1), Inches(3.4), Inches(8), Inches(0.6))
    tf = subtitle.text_frame
    p = tf.paragraphs[0]
    p.text = "Foreign Trade Sales Annual Summary Report"
    p.font.size = Pt(18)
    p.font.color.rgb = COLORS['primary_light']
    p.font.name = '微软雅黑'

    # 分隔线
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1), Inches(4.2), Inches(3), Pt(4))
    line.fill.solid()
    line.fill.fore_color.rgb = COLORS['gold']
    line.line.fill.background()

    # 汇报人信息
    info_items = [
        "汇报人：[您的姓名]",
        "部　门：[外贸部/国际业务部]",
        "日　期：2024年12月"
    ]

    for i, item in enumerate(info_items):
        info = slide.shapes.add_textbox(Inches(1), Inches(4.8 + i * 0.45), Inches(5), Inches(0.4))
        tf = info.text_frame
        p = tf.paragraphs[0]
        p.text = item
        p.font.size = Pt(16)
        p.font.color.rgb = COLORS['dark_text']
        p.font.name = '微软雅黑'

def create_toc_slide(prs):
    """第2页：目录"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "目 录", font_size=40)
    add_subtitle(slide, "CONTENTS")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    # 目录项
    toc_items = [
        ("01", "年度业绩概览", "Annual Performance Overview"),
        ("02", "销售数据分析", "Sales Data Analysis"),
        ("03", "客户开发与维护", "Customer Development"),
        ("04", "市场拓展成果", "Market Expansion"),
        ("05", "工作挑战与解决", "Challenges & Solutions"),
        ("06", "明年工作计划", "Next Year Plan"),
    ]

    for i, (num, title, eng) in enumerate(toc_items):
        row = i // 2
        col = i % 2
        left = Inches(0.8 + col * 4.5)
        top = Inches(2 + row * 1.6)

        # 序号圆圈
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, left, top, Inches(0.6), Inches(0.6))
        circle.fill.solid()
        circle.fill.fore_color.rgb = COLORS['primary']
        circle.line.fill.background()

        num_box = slide.shapes.add_textbox(left, top + Inches(0.12), Inches(0.6), Inches(0.4))
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = COLORS['white']
        p.font.name = '微软雅黑'
        p.alignment = PP_ALIGN.CENTER

        # 标题
        title_box = slide.shapes.add_textbox(left + Inches(0.8), top, Inches(3), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = COLORS['dark_text']
        p.font.name = '微软雅黑'

        # 英文
        eng_box = slide.shapes.add_textbox(left + Inches(0.8), top + Inches(0.35), Inches(3), Inches(0.3))
        tf = eng_box.text_frame
        p = tf.paragraphs[0]
        p.text = eng
        p.font.size = Pt(11)
        p.font.color.rgb = COLORS['gray_text']
        p.font.name = '微软雅黑'

    add_page_number(slide, 2)

def create_profile_slide(prs):
    """第3页：个人简介"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "个人简介")
    add_subtitle(slide, "Personal Profile")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    # 左侧信息卡
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.8), Inches(3.5), Inches(5))
    card.fill.solid()
    card.fill.fore_color.rgb = COLORS['primary']
    card.line.fill.background()

    # 头像占位
    avatar = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1.5), Inches(2.2), Inches(1.5), Inches(1.5))
    avatar.fill.solid()
    avatar.fill.fore_color.rgb = COLORS['white']
    avatar.line.fill.background()

    avatar_text = slide.shapes.add_textbox(Inches(1.5), Inches(2.7), Inches(1.5), Inches(0.5))
    tf = avatar_text.text_frame
    p = tf.paragraphs[0]
    p.text = "照片"
    p.font.size = Pt(14)
    p.font.color.rgb = COLORS['gray_text']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    # 姓名
    name = slide.shapes.add_textbox(Inches(0.5), Inches(3.9), Inches(3.5), Inches(0.5))
    tf = name.text_frame
    p = tf.paragraphs[0]
    p.text = "[您的姓名]"
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = COLORS['white']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    # 职位
    position = slide.shapes.add_textbox(Inches(0.5), Inches(4.4), Inches(3.5), Inches(0.4))
    tf = position.text_frame
    p = tf.paragraphs[0]
    p.text = "外贸业务员 / 高级业务经理"
    p.font.size = Pt(14)
    p.font.color.rgb = COLORS['light_blue']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    # 联系方式
    contact_items = ["📧 email@company.com", "📱 +86 138-xxxx-xxxx", "🌐 www.company.com"]
    for i, item in enumerate(contact_items):
        contact = slide.shapes.add_textbox(Inches(0.7), Inches(5.2 + i * 0.4), Inches(3), Inches(0.35))
        tf = contact.text_frame
        p = tf.paragraphs[0]
        p.text = item
        p.font.size = Pt(11)
        p.font.color.rgb = COLORS['white']
        p.font.name = '微软雅黑'

    # 右侧详细信息
    info_sections = [
        ("工作经历", ["• 入职时间：20XX年XX月", "• 工作年限：X年外贸经验", "• 负责区域：[欧美/东南亚/中东等]"]),
        ("专业技能", ["• 熟练掌握英语/西班牙语等外语", "• 精通阿里巴巴/环球资源等B2B平台", "• 熟悉外贸流程及国际贸易法规"]),
        ("个人优势", ["• 出色的沟通能力和谈判技巧", "• 丰富的客户开发和维护经验", "• 良好的团队协作和抗压能力"])
    ]

    top = Inches(1.8)
    for section_title, items in info_sections:
        # 标题
        section = slide.shapes.add_textbox(Inches(4.3), top, Inches(5), Inches(0.4))
        tf = section.text_frame
        p = tf.paragraphs[0]
        p.text = section_title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = COLORS['primary']
        p.font.name = '微软雅黑'

        top += Inches(0.45)

        for item in items:
            item_box = slide.shapes.add_textbox(Inches(4.3), top, Inches(5.2), Inches(0.35))
            tf = item_box.text_frame
            p = tf.paragraphs[0]
            p.text = item
            p.font.size = Pt(12)
            p.font.color.rgb = COLORS['dark_text']
            p.font.name = '微软雅黑'
            top += Inches(0.35)

        top += Inches(0.3)

    add_page_number(slide, 3)

def create_performance_overview_slide(prs):
    """第4页：年度业绩概览"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "年度业绩概览")
    add_subtitle(slide, "Annual Performance Overview")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    # 四个核心数据卡片
    cards = [
        ("年度销售额", "$XXX万", COLORS['primary'], "完成率：XX%"),
        ("新增客户", "XX家", COLORS['accent'], "目标：XX家"),
        ("订单数量", "XXX单", COLORS['green'], "同比增长XX%"),
        ("利润贡献", "$XX万", COLORS['gold'], "占比：XX%"),
    ]

    for i, (title, value, color, note) in enumerate(cards):
        left = Inches(0.5 + i * 2.4)
        top = Inches(1.9)

        # 卡片背景
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, Inches(2.2), Inches(1.8))
        card.fill.solid()
        card.fill.fore_color.rgb = color
        card.line.fill.background()

        # 数值
        value_box = slide.shapes.add_textbox(left, top + Inches(0.3), Inches(2.2), Inches(0.7))
        tf = value_box.text_frame
        p = tf.paragraphs[0]
        p.text = value
        p.font.size = Pt(32)
        p.font.bold = True
        p.font.color.rgb = COLORS['white']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

        # 标题
        title_box = slide.shapes.add_textbox(left, top + Inches(0.95), Inches(2.2), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(14)
        p.font.color.rgb = COLORS['white']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

        # 备注
        note_box = slide.shapes.add_textbox(left, top + Inches(1.35), Inches(2.2), Inches(0.35))
        tf = note_box.text_frame
        p = tf.paragraphs[0]
        p.text = note
        p.font.size = Pt(10)
        p.font.color.rgb = RgbColor(0xFF, 0xFF, 0xFF)
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

    # 业绩亮点
    highlights_title = slide.shapes.add_textbox(Inches(0.5), Inches(4), Inches(3), Inches(0.4))
    tf = highlights_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎年度业绩亮点"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    highlights = [
        "成功开发XX个重点客户，累计贡献销售额$XX万",
        "独立完成XX个大型订单，单笔最高金额$XX万",
        "客户满意度达到XX%，复购率同比提升XX%",
        "开拓XX个新市场区域，建立稳定合作关系"
    ]

    add_bullet_points(slide, Inches(0.5), Inches(4.5), Inches(4.5), Inches(2.5), highlights, font_size=13)

    # 业绩增长图表占位
    chart_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.2), Inches(4), Inches(4.3), Inches(2.8))
    chart_box.fill.solid()
    chart_box.fill.fore_color.rgb = COLORS['light_gray']
    chart_box.line.color.rgb = COLORS['primary_light']

    chart_text = slide.shapes.add_textbox(Inches(5.2), Inches(5.1), Inches(4.3), Inches(0.5))
    tf = chart_text.text_frame
    p = tf.paragraphs[0]
    p.text = "[插入业绩增长图表]"
    p.font.size = Pt(14)
    p.font.color.rgb = COLORS['gray_text']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    add_page_number(slide, 4)

def create_sales_data_slide(prs):
    """第5页：销售数据分析"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "销售数据分析")
    add_subtitle(slide, "Sales Data Analysis")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    # 左侧：月度销售趋势
    trend_title = slide.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(4), Inches(0.4))
    tf = trend_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎月度销售趋势"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    # 图表占位
    chart1 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(2.2), Inches(4.3), Inches(2.3))
    chart1.fill.solid()
    chart1.fill.fore_color.rgb = COLORS['light_gray']
    chart1.line.color.rgb = COLORS['primary_light']

    chart1_text = slide.shapes.add_textbox(Inches(0.5), Inches(3.1), Inches(4.3), Inches(0.5))
    tf = chart1_text.text_frame
    p = tf.paragraphs[0]
    p.text = "[插入月度销售趋势图]"
    p.font.size = Pt(12)
    p.font.color.rgb = COLORS['gray_text']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    # 右侧：产品销售占比
    pie_title = slide.shapes.add_textbox(Inches(5.2), Inches(1.8), Inches(4), Inches(0.4))
    tf = pie_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎产品销售占比"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    # 饼图占位
    chart2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.2), Inches(2.2), Inches(4.3), Inches(2.3))
    chart2.fill.solid()
    chart2.fill.fore_color.rgb = COLORS['light_gray']
    chart2.line.color.rgb = COLORS['primary_light']

    chart2_text = slide.shapes.add_textbox(Inches(5.2), Inches(3.1), Inches(4.3), Inches(0.5))
    tf = chart2_text.text_frame
    p = tf.paragraphs[0]
    p.text = "[插入产品销售占比图]"
    p.font.size = Pt(12)
    p.font.color.rgb = COLORS['gray_text']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    # 数据分析要点
    analysis_title = slide.shapes.add_textbox(Inches(0.5), Inches(4.8), Inches(4), Inches(0.4))
    tf = analysis_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎数据分析要点"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    analysis_points = [
        "Q3-Q4销售额增长明显，环比增长XX%",
        "产品A销售占比最高，达XX%",
        "欧美市场贡献主要营收，占比XX%"
    ]
    add_bullet_points(slide, Inches(0.5), Inches(5.2), Inches(4.3), Inches(1.8), analysis_points, font_size=12)

    # 地区销售分布
    region_title = slide.shapes.add_textbox(Inches(5.2), Inches(4.8), Inches(4), Inches(0.4))
    tf = region_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎地区销售分布"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    regions = [
        ("北美市场", "35%", COLORS['primary']),
        ("欧洲市场", "28%", COLORS['accent']),
        ("东南亚", "22%", COLORS['green']),
        ("其他地区", "15%", COLORS['gold']),
    ]

    for i, (region, percent, color) in enumerate(regions):
        # 进度条背景
        bar_bg = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.2), Inches(5.3 + i * 0.45), Inches(3), Inches(0.25))
        bar_bg.fill.solid()
        bar_bg.fill.fore_color.rgb = COLORS['light_gray']
        bar_bg.line.fill.background()

        # 进度条
        width = float(percent.strip('%')) / 100 * 3
        bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.2), Inches(5.3 + i * 0.45), Inches(width), Inches(0.25))
        bar.fill.solid()
        bar.fill.fore_color.rgb = color
        bar.line.fill.background()

        # 标签
        label = slide.shapes.add_textbox(Inches(8.4), Inches(5.25 + i * 0.45), Inches(1.2), Inches(0.3))
        tf = label.text_frame
        p = tf.paragraphs[0]
        p.text = f"{region} {percent}"
        p.font.size = Pt(10)
        p.font.color.rgb = COLORS['dark_text']
        p.font.name = '微软雅黑'

    add_page_number(slide, 5)

def create_customer_development_slide(prs):
    """第6页：客户开发情况"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "客户开发情况")
    add_subtitle(slide, "Customer Development")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    # 客户数据卡片
    customer_stats = [
        ("新增客户", "XX家", "目标完成率XX%"),
        ("有效询盘", "XXX条", "转化率XX%"),
        ("成交客户", "XX家", "成交率XX%"),
    ]

    for i, (title, value, note) in enumerate(customer_stats):
        left = Inches(0.5 + i * 3.2)

        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(1.9), Inches(2.9), Inches(1.3))
        card.fill.solid()
        card.fill.fore_color.rgb = COLORS['light_blue']
        card.line.fill.background()

        value_box = slide.shapes.add_textbox(left, Inches(2.1), Inches(2.9), Inches(0.6))
        tf = value_box.text_frame
        p = tf.paragraphs[0]
        p.text = value
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = COLORS['primary']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

        title_box = slide.shapes.add_textbox(left, Inches(2.65), Inches(2.9), Inches(0.35))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(12)
        p.font.color.rgb = COLORS['dark_text']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

        note_box = slide.shapes.add_textbox(left, Inches(2.95), Inches(2.9), Inches(0.3))
        tf = note_box.text_frame
        p = tf.paragraphs[0]
        p.text = note
        p.font.size = Pt(10)
        p.font.color.rgb = COLORS['gray_text']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

    # 客户开发渠道
    channel_title = slide.shapes.add_textbox(Inches(0.5), Inches(3.5), Inches(4), Inches(0.4))
    tf = channel_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎客户开发渠道"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    channels = [
        ("阿里巴巴国际站", "40%"),
        ("展会获客", "25%"),
        ("客户转介绍", "20%"),
        ("Google开发", "10%"),
        ("其他渠道", "5%"),
    ]

    for i, (channel, percent) in enumerate(channels):
        channel_box = slide.shapes.add_textbox(Inches(0.5), Inches(3.95 + i * 0.4), Inches(2.5), Inches(0.35))
        tf = channel_box.text_frame
        p = tf.paragraphs[0]
        p.text = channel
        p.font.size = Pt(12)
        p.font.color.rgb = COLORS['dark_text']
        p.font.name = '微软雅黑'

        percent_box = slide.shapes.add_textbox(Inches(3), Inches(3.95 + i * 0.4), Inches(1), Inches(0.35))
        tf = percent_box.text_frame
        p = tf.paragraphs[0]
        p.text = percent
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = COLORS['primary']
        p.font.name = '微软雅黑'

    # 客户开发经验
    exp_title = slide.shapes.add_textbox(Inches(5.2), Inches(3.5), Inches(4), Inches(0.4))
    tf = exp_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎客户开发经验总结"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    experiences = [
        "精准定位目标客户，提高开发效率",
        "多渠道组合开发，分散风险",
        "及时跟进询盘，把握成交时机",
        "建立客户档案，实现精细化管理",
        "提供专业服务，赢得客户信任"
    ]
    add_bullet_points(slide, Inches(5.2), Inches(3.95), Inches(4.3), Inches(2.5), experiences, font_size=12)

    add_page_number(slide, 6)

def create_key_customers_slide(prs):
    """第7页：重点客户维护"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "重点客户维护")
    add_subtitle(slide, "Key Account Management")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    # 重点客户列表
    customers_title = slide.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(4), Inches(0.4))
    tf = customers_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎TOP 5 重点客户"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    # 表格样式的客户列表
    headers = ["排名", "客户名称", "地区", "年采购额"]
    col_widths = [0.6, 2.2, 1.2, 1.2]

    # 表头
    for j, (header, width) in enumerate(zip(headers, col_widths)):
        left = Inches(0.5 + sum(col_widths[:j]))
        header_box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, Inches(2.2), Inches(width), Inches(0.4))
        header_box.fill.solid()
        header_box.fill.fore_color.rgb = COLORS['primary']
        header_box.line.fill.background()

        text_box = slide.shapes.add_textbox(left, Inches(2.25), Inches(width), Inches(0.35))
        tf = text_box.text_frame
        p = tf.paragraphs[0]
        p.text = header
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = COLORS['white']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

    # 数据行
    customers = [
        ("1", "[客户A公司]", "美国", "$XX万"),
        ("2", "[客户B公司]", "德国", "$XX万"),
        ("3", "[客户C公司]", "英国", "$XX万"),
        ("4", "[客户D公司]", "澳大利亚", "$XX万"),
        ("5", "[客户E公司]", "加拿大", "$XX万"),
    ]

    for i, row_data in enumerate(customers):
        bg_color = COLORS['light_blue'] if i % 2 == 0 else COLORS['white']
        for j, (data, width) in enumerate(zip(row_data, col_widths)):
            left = Inches(0.5 + sum(col_widths[:j]))
            cell = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, Inches(2.6 + i * 0.4), Inches(width), Inches(0.4))
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_color
            cell.line.color.rgb = COLORS['light_gray']
            cell.line.width = Pt(0.5)

            text_box = slide.shapes.add_textbox(left, Inches(2.65 + i * 0.4), Inches(width), Inches(0.35))
            tf = text_box.text_frame
            p = tf.paragraphs[0]
            p.text = data
            p.font.size = Pt(10)
            p.font.color.rgb = COLORS['dark_text']
            p.alignment = PP_ALIGN.CENTER
            p.font.name = '微软雅黑'

    # 客户维护策略
    strategy_title = slide.shapes.add_textbox(Inches(5.8), Inches(1.8), Inches(4), Inches(0.4))
    tf = strategy_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎客户维护策略"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    strategies = [
        "定期回访沟通，了解客户需求变化",
        "节日问候，维系客户感情",
        "优先供货，保障客户利益",
        "提供增值服务，提升客户粘性",
        "及时处理投诉，化解客户不满"
    ]
    add_bullet_points(slide, Inches(5.8), Inches(2.2), Inches(3.8), Inches(2.5), strategies, font_size=11)

    # 客户满意度
    satisfaction_title = slide.shapes.add_textbox(Inches(0.5), Inches(4.9), Inches(9), Inches(0.4))
    tf = satisfaction_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎客户满意度与复购率"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    metrics = [
        ("客户满意度", "95%", COLORS['green']),
        ("客户复购率", "82%", COLORS['primary']),
        ("客户投诉率", "2%", COLORS['gold']),
        ("客户流失率", "3%", COLORS['red']),
    ]

    for i, (metric, value, color) in enumerate(metrics):
        left = Inches(0.5 + i * 2.4)

        metric_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(5.3), Inches(2.2), Inches(1.2))
        metric_card.fill.solid()
        metric_card.fill.fore_color.rgb = COLORS['white']
        metric_card.line.color.rgb = color
        metric_card.line.width = Pt(2)

        value_box = slide.shapes.add_textbox(left, Inches(5.4), Inches(2.2), Inches(0.5))
        tf = value_box.text_frame
        p = tf.paragraphs[0]
        p.text = value
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = color
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

        metric_box = slide.shapes.add_textbox(left, Inches(5.9), Inches(2.2), Inches(0.35))
        tf = metric_box.text_frame
        p = tf.paragraphs[0]
        p.text = metric
        p.font.size = Pt(11)
        p.font.color.rgb = COLORS['dark_text']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

    add_page_number(slide, 7)

def create_market_expansion_slide(prs):
    """第8页：市场拓展成果"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "市场拓展成果")
    add_subtitle(slide, "Market Expansion Results")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    # 市场地图占位
    map_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.9), Inches(5), Inches(2.8))
    map_box.fill.solid()
    map_box.fill.fore_color.rgb = COLORS['light_gray']
    map_box.line.color.rgb = COLORS['primary_light']

    map_text = slide.shapes.add_textbox(Inches(0.5), Inches(3.1), Inches(5), Inches(0.5))
    tf = map_text.text_frame
    p = tf.paragraphs[0]
    p.text = "[插入市场分布地图]"
    p.font.size = Pt(14)
    p.font.color.rgb = COLORS['gray_text']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    # 市场拓展数据
    market_title = slide.shapes.add_textbox(Inches(5.8), Inches(1.9), Inches(4), Inches(0.4))
    tf = market_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎新开拓市场"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    markets = [
        ("🇺🇸 北美市场", "新增XX家客户"),
        ("🇪🇺 欧洲市场", "新增XX家客户"),
        ("🇦🇺 澳洲市场", "新增XX家客户"),
        ("🌏 东南亚市场", "新增XX家客户"),
    ]

    for i, (market, result) in enumerate(markets):
        market_box = slide.shapes.add_textbox(Inches(5.8), Inches(2.35 + i * 0.5), Inches(2), Inches(0.4))
        tf = market_box.text_frame
        p = tf.paragraphs[0]
        p.text = market
        p.font.size = Pt(12)
        p.font.color.rgb = COLORS['dark_text']
        p.font.name = '微软雅黑'

        result_box = slide.shapes.add_textbox(Inches(7.8), Inches(2.35 + i * 0.5), Inches(1.8), Inches(0.4))
        tf = result_box.text_frame
        p = tf.paragraphs[0]
        p.text = result
        p.font.size = Pt(11)
        p.font.color.rgb = COLORS['primary']
        p.font.name = '微软雅黑'

    # 拓展策略
    strategy_title = slide.shapes.add_textbox(Inches(0.5), Inches(5), Inches(4), Inches(0.4))
    tf = strategy_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎市场拓展策略"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    strategies = [
        "参加国际展会，提升品牌曝光",
        "本地化营销，适应目标市场",
        "建立海外仓，缩短交货周期"
    ]
    add_bullet_points(slide, Inches(0.5), Inches(5.4), Inches(4.5), Inches(1.5), strategies, font_size=12)

    # 成果总结
    result_title = slide.shapes.add_textbox(Inches(5.8), Inches(5), Inches(4), Inches(0.4))
    tf = result_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎拓展成果"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    results = [
        "新市场贡献销售额$XX万",
        "市场覆盖率提升XX%",
        "品牌知名度显著提高"
    ]
    add_bullet_points(slide, Inches(5.8), Inches(5.4), Inches(3.8), Inches(1.5), results, font_size=12)

    add_page_number(slide, 8)

def create_product_promotion_slide(prs):
    """第9页：产品推广总结"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "产品推广总结")
    add_subtitle(slide, "Product Promotion Summary")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    # 热销产品
    hot_title = slide.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(4), Inches(0.4))
    tf = hot_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎年度热销产品TOP 3"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    products = [
        ("🥇", "[产品名称A]", "销售额$XX万", "占比XX%"),
        ("🥈", "[产品名称B]", "销售额$XX万", "占比XX%"),
        ("🥉", "[产品名称C]", "销售额$XX万", "占比XX%"),
    ]

    for i, (medal, name, sales, percent) in enumerate(products):
        top = Inches(2.3 + i * 0.9)

        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), top, Inches(4.5), Inches(0.8))
        card.fill.solid()
        card.fill.fore_color.rgb = COLORS['light_blue']
        card.line.fill.background()

        medal_box = slide.shapes.add_textbox(Inches(0.6), top + Inches(0.2), Inches(0.5), Inches(0.4))
        tf = medal_box.text_frame
        p = tf.paragraphs[0]
        p.text = medal
        p.font.size = Pt(20)

        name_box = slide.shapes.add_textbox(Inches(1.1), top + Inches(0.1), Inches(2), Inches(0.35))
        tf = name_box.text_frame
        p = tf.paragraphs[0]
        p.text = name
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = COLORS['dark_text']
        p.font.name = '微软雅黑'

        sales_box = slide.shapes.add_textbox(Inches(1.1), top + Inches(0.45), Inches(2), Inches(0.3))
        tf = sales_box.text_frame
        p = tf.paragraphs[0]
        p.text = sales
        p.font.size = Pt(11)
        p.font.color.rgb = COLORS['gray_text']
        p.font.name = '微软雅黑'

        percent_box = slide.shapes.add_textbox(Inches(3.8), top + Inches(0.25), Inches(1), Inches(0.35))
        tf = percent_box.text_frame
        p = tf.paragraphs[0]
        p.text = percent
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = COLORS['primary']
        p.font.name = '微软雅黑'

    # 推广渠道效果
    channel_title = slide.shapes.add_textbox(Inches(5.5), Inches(1.8), Inches(4), Inches(0.4))
    tf = channel_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎推广渠道效果"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    # 图表占位
    chart = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.5), Inches(2.2), Inches(4), Inches(2.8))
    chart.fill.solid()
    chart.fill.fore_color.rgb = COLORS['light_gray']
    chart.line.color.rgb = COLORS['primary_light']

    chart_text = slide.shapes.add_textbox(Inches(5.5), Inches(3.4), Inches(4), Inches(0.5))
    tf = chart_text.text_frame
    p = tf.paragraphs[0]
    p.text = "[插入推广渠道效果图]"
    p.font.size = Pt(12)
    p.font.color.rgb = COLORS['gray_text']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    # 推广经验
    exp_title = slide.shapes.add_textbox(Inches(0.5), Inches(5.3), Inches(9), Inches(0.4))
    tf = exp_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎产品推广经验"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    exp_points = [
        "深入了解产品特性，准确传达产品价值",
        "针对不同市场定制推广方案，提高转化率",
        "利用社交媒体和视频营销，增加产品曝光",
        "收集客户反馈，持续优化产品推广策略"
    ]
    add_bullet_points(slide, Inches(0.5), Inches(5.7), Inches(9), Inches(1.3), exp_points, font_size=12)

    add_page_number(slide, 9)

def create_team_collaboration_slide(prs):
    """第10页：团队协作与支持"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "团队协作与支持")
    add_subtitle(slide, "Team Collaboration & Support")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    # 协作内容
    collab_items = [
        ("🤝", "跨部门协作", "与生产、物流、财务等部门紧密配合，确保订单顺利交付"),
        ("📊", "信息共享", "及时共享市场信息和客户反馈，助力公司决策"),
        ("🎯", "目标协同", "与团队成员共同完成部门销售目标"),
        ("💡", "经验分享", "组织客户开发经验分享会，帮助新同事快速成长"),
    ]

    for i, (icon, title, desc) in enumerate(collab_items):
        top = Inches(1.9 + i * 1.1)

        # 图标背景
        icon_bg = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.5), top, Inches(0.7), Inches(0.7))
        icon_bg.fill.solid()
        icon_bg.fill.fore_color.rgb = COLORS['primary']
        icon_bg.line.fill.background()

        icon_box = slide.shapes.add_textbox(Inches(0.5), top + Inches(0.15), Inches(0.7), Inches(0.5))
        tf = icon_box.text_frame
        p = tf.paragraphs[0]
        p.text = icon
        p.font.size = Pt(18)
        p.alignment = PP_ALIGN.CENTER

        title_box = slide.shapes.add_textbox(Inches(1.4), top, Inches(3), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = COLORS['dark_text']
        p.font.name = '微软雅黑'

        desc_box = slide.shapes.add_textbox(Inches(1.4), top + Inches(0.35), Inches(8), Inches(0.5))
        tf = desc_box.text_frame
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = COLORS['gray_text']
        p.font.name = '微软雅黑'

    # 感谢支持
    thanks_title = slide.shapes.add_textbox(Inches(0.5), Inches(6), Inches(9), Inches(0.4))
    tf = thanks_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎特别感谢"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    thanks_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.4), Inches(9), Inches(0.5))
    tf = thanks_box.text_frame
    p = tf.paragraphs[0]
    p.text = "感谢[领导姓名]的指导与支持，感谢[部门/同事]的协助与配合，正是因为大家的共同努力，才取得了今年的优异成绩。"
    p.font.size = Pt(12)
    p.font.color.rgb = COLORS['dark_text']
    p.font.name = '微软雅黑'

    add_page_number(slide, 10)

def create_challenges_slide(prs):
    """第11页：工作中的挑战"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "工作中的挑战")
    add_subtitle(slide, "Challenges in Work")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    challenges = [
        ("市场竞争加剧", "同行竞争激烈，价格战频繁，利润空间被压缩"),
        ("客户需求多变", "客户需求日益个性化，交期要求越来越短"),
        ("汇率波动影响", "汇率波动频繁，影响报价和利润核算"),
        ("供应链不稳定", "原材料价格波动，交期不确定性增加"),
    ]

    for i, (title, desc) in enumerate(challenges):
        row = i // 2
        col = i % 2
        left = Inches(0.5 + col * 4.75)
        top = Inches(1.9 + row * 2.4)

        # 挑战卡片
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, Inches(4.5), Inches(2.1))
        card.fill.solid()
        card.fill.fore_color.rgb = COLORS['white']
        card.line.color.rgb = COLORS['red']
        card.line.width = Pt(2)

        # 警告图标
        icon = slide.shapes.add_shape(MSO_SHAPE.OVAL, left + Inches(0.2), top + Inches(0.2), Inches(0.5), Inches(0.5))
        icon.fill.solid()
        icon.fill.fore_color.rgb = COLORS['red']
        icon.line.fill.background()

        icon_text = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.25), Inches(0.5), Inches(0.4))
        tf = icon_text.text_frame
        p = tf.paragraphs[0]
        p.text = "!"
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = COLORS['white']
        p.alignment = PP_ALIGN.CENTER

        # 标题
        title_box = slide.shapes.add_textbox(left + Inches(0.8), top + Inches(0.25), Inches(3.5), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = COLORS['red']
        p.font.name = '微软雅黑'

        # 描述
        desc_box = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.85), Inches(4.1), Inches(1))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = COLORS['dark_text']
        p.font.name = '微软雅黑'
        p.line_spacing = 1.5

    # 底部总结
    summary = slide.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(9), Inches(0.5))
    tf = summary.text_frame
    p = tf.paragraphs[0]
    p.text = "面对挑战，我们需要保持积极心态，不断学习提升，寻找突破口。"
    p.font.size = Pt(13)
    p.font.italic = True
    p.font.color.rgb = COLORS['gray_text']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    add_page_number(slide, 11)

def create_solutions_slide(prs):
    """第12页：解决方案与收获"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "解决方案与收获")
    add_subtitle(slide, "Solutions & Achievements")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    solutions = [
        ("差异化竞争", "专注产品质量和服务，建立竞争壁垒", COLORS['green']),
        ("快速响应", "优化内部流程，缩短响应时间", COLORS['primary']),
        ("风险对冲", "采用远期结汇，锁定汇率风险", COLORS['accent']),
        ("供应商管理", "建立备选供应商体系，分散风险", COLORS['gold']),
    ]

    for i, (title, desc, color) in enumerate(solutions):
        row = i // 2
        col = i % 2
        left = Inches(0.5 + col * 4.75)
        top = Inches(1.9 + row * 1.5)

        # 解决方案卡片
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, Inches(4.5), Inches(1.3))
        card.fill.solid()
        card.fill.fore_color.rgb = color
        card.line.fill.background()

        # 标题
        title_box = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.15), Inches(4.1), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = "✓ " + title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = COLORS['white']
        p.font.name = '微软雅黑'

        # 描述
        desc_box = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.55), Inches(4.1), Inches(0.6))
        tf = desc_box.text_frame
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = COLORS['white']
        p.font.name = '微软雅黑'

    # 收获总结
    harvest_title = slide.shapes.add_textbox(Inches(0.5), Inches(5.1), Inches(9), Inches(0.4))
    tf = harvest_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎年度收获"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    harvests = [
        "业务能力显著提升，成功处理多个复杂订单",
        "客户关系管理更加成熟，建立了稳定的客户群",
        "市场洞察力增强，能够准确把握市场趋势",
        "抗压能力提高，面对困难更加从容"
    ]
    add_bullet_points(slide, Inches(0.5), Inches(5.5), Inches(9), Inches(1.5), harvests, font_size=12)

    add_page_number(slide, 12)

def create_self_improvement_slide(prs):
    """第13页：自我提升与学习"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "自我提升与学习")
    add_subtitle(slide, "Self Improvement & Learning")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    # 学习内容
    learning_items = [
        ("📚", "专业知识", ["完成XX门外贸相关课程", "取得XX资格证书", "阅读XX本行业书籍"]),
        ("💻", "技能提升", ["熟练掌握XX办公软件", "学习数据分析工具", "提升外语口语能力"]),
        ("🎯", "能力培养", ["参加XX次业务培训", "完成XX个实战项目", "积累XX条行业人脉"]),
    ]

    for i, (icon, title, items) in enumerate(learning_items):
        left = Inches(0.5 + i * 3.2)

        # 图标
        icon_bg = slide.shapes.add_shape(MSO_SHAPE.OVAL, left + Inches(0.9), Inches(1.9), Inches(0.8), Inches(0.8))
        icon_bg.fill.solid()
        icon_bg.fill.fore_color.rgb = COLORS['primary']
        icon_bg.line.fill.background()

        icon_box = slide.shapes.add_textbox(left + Inches(0.9), Inches(2.05), Inches(0.8), Inches(0.6))
        tf = icon_box.text_frame
        p = tf.paragraphs[0]
        p.text = icon
        p.font.size = Pt(22)
        p.alignment = PP_ALIGN.CENTER

        # 标题
        title_box = slide.shapes.add_textbox(left, Inches(2.8), Inches(2.9), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = COLORS['primary']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

        # 列表项
        for j, item in enumerate(items):
            item_box = slide.shapes.add_textbox(left, Inches(3.3 + j * 0.4), Inches(2.9), Inches(0.35))
            tf = item_box.text_frame
            p = tf.paragraphs[0]
            p.text = "• " + item
            p.font.size = Pt(11)
            p.font.color.rgb = COLORS['dark_text']
            p.alignment = PP_ALIGN.CENTER
            p.font.name = '微软雅黑'

    # 不足与改进
    improve_title = slide.shapes.add_textbox(Inches(0.5), Inches(5), Inches(4), Inches(0.4))
    tf = improve_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎不足之处"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['red']
    p.font.name = '微软雅黑'

    shortcomings = [
        "时间管理有待加强",
        "部分产品知识不够深入",
        "谈判技巧需要提升"
    ]
    add_bullet_points(slide, Inches(0.5), Inches(5.4), Inches(4.5), Inches(1.5), shortcomings, font_size=12)

    # 改进方向
    direction_title = slide.shapes.add_textbox(Inches(5.5), Inches(5), Inches(4), Inches(0.4))
    tf = direction_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎改进方向"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['green']
    p.font.name = '微软雅黑'

    directions = [
        "制定详细工作计划",
        "深入学习产品技术",
        "参加谈判技巧培训"
    ]
    add_bullet_points(slide, Inches(5.5), Inches(5.4), Inches(4), Inches(1.5), directions, font_size=12)

    add_page_number(slide, 13)

def create_next_year_plan_slide(prs):
    """第14页：明年工作计划"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['white'])
    add_decorative_element(slide, 'top_right')

    add_title(slide, "明年工作计划")
    add_subtitle(slide, "Next Year Work Plan")
    add_divider_line(slide, Inches(0.5), Inches(1.4), Inches(2))

    # 核心目标
    goals_title = slide.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(9), Inches(0.4))
    tf = goals_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎核心目标"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    goals = [
        ("销售目标", "$XXX万", "同比增长XX%"),
        ("新客户", "XX家", "开发重点区域"),
        ("复购率", "XX%", "提升客户粘性"),
    ]

    for i, (title, value, note) in enumerate(goals):
        left = Inches(0.5 + i * 3.2)

        goal_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(2.2), Inches(2.9), Inches(1.2))
        goal_card.fill.solid()
        goal_card.fill.fore_color.rgb = COLORS['primary']
        goal_card.line.fill.background()

        value_box = slide.shapes.add_textbox(left, Inches(2.35), Inches(2.9), Inches(0.5))
        tf = value_box.text_frame
        p = tf.paragraphs[0]
        p.text = value
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = COLORS['white']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

        title_box = slide.shapes.add_textbox(left, Inches(2.85), Inches(2.9), Inches(0.3))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(12)
        p.font.color.rgb = COLORS['light_blue']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

        note_box = slide.shapes.add_textbox(left, Inches(3.1), Inches(2.9), Inches(0.25))
        tf = note_box.text_frame
        p = tf.paragraphs[0]
        p.text = note
        p.font.size = Pt(10)
        p.font.color.rgb = COLORS['white']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

    # 行动计划
    action_title = slide.shapes.add_textbox(Inches(0.5), Inches(3.6), Inches(4.5), Inches(0.4))
    tf = action_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎行动计划"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    actions = [
        "Q1：重点开发XX市场，参加XX展会",
        "Q2：优化客户服务流程，提升满意度",
        "Q3：推广新产品线，拓展业务范围",
        "Q4：冲刺年度目标，完成业绩指标"
    ]
    add_bullet_points(slide, Inches(0.5), Inches(4), Inches(4.5), Inches(2), actions, font_size=12)

    # 资源需求
    resource_title = slide.shapes.add_textbox(Inches(5.5), Inches(3.6), Inches(4), Inches(0.4))
    tf = resource_title.text_frame
    p = tf.paragraphs[0]
    p.text = "▎资源需求"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = COLORS['primary']
    p.font.name = '微软雅黑'

    resources = [
        "市场推广费用支持",
        "展会参展名额",
        "产品培训资源",
        "跨部门协作支持"
    ]
    add_bullet_points(slide, Inches(5.5), Inches(4), Inches(4), Inches(2), resources, font_size=12)

    # 承诺
    commitment = slide.shapes.add_textbox(Inches(0.5), Inches(6.3), Inches(9), Inches(0.5))
    tf = commitment.text_frame
    p = tf.paragraphs[0]
    p.text = "新的一年，我将以更高的标准要求自己，全力以赴完成各项目标！"
    p.font.size = Pt(13)
    p.font.italic = True
    p.font.color.rgb = COLORS['primary']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    add_page_number(slide, 14)

def create_thank_you_slide(prs):
    """第15页：致谢页"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_solid_background(slide, COLORS['primary'])

    # 装饰圆圈
    circle1 = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(-1), Inches(-1), Inches(3), Inches(3))
    circle1.fill.solid()
    circle1.fill.fore_color.rgb = COLORS['primary_light']
    circle1.line.fill.background()

    circle2 = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(8), Inches(5), Inches(3), Inches(3))
    circle2.fill.solid()
    circle2.fill.fore_color.rgb = COLORS['primary_light']
    circle2.line.fill.background()

    # 感谢文字
    thanks = slide.shapes.add_textbox(Inches(0), Inches(2.5), Inches(10), Inches(1))
    tf = thanks.text_frame
    p = tf.paragraphs[0]
    p.text = "感谢聆听"
    p.font.size = Pt(56)
    p.font.bold = True
    p.font.color.rgb = COLORS['white']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    # 英文
    thanks_en = slide.shapes.add_textbox(Inches(0), Inches(3.5), Inches(10), Inches(0.6))
    tf = thanks_en.text_frame
    p = tf.paragraphs[0]
    p.text = "THANK YOU"
    p.font.size = Pt(24)
    p.font.color.rgb = COLORS['light_blue']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

    # 分隔线
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.5), Inches(4.3), Inches(3), Pt(3))
    line.fill.solid()
    line.fill.fore_color.rgb = COLORS['gold']
    line.line.fill.background()

    # 联系信息
    contact_info = [
        "[您的姓名]",
        "📧 email@company.com",
        "📱 +86 138-xxxx-xxxx"
    ]

    for i, info in enumerate(contact_info):
        info_box = slide.shapes.add_textbox(Inches(0), Inches(4.8 + i * 0.4), Inches(10), Inches(0.4))
        tf = info_box.text_frame
        p = tf.paragraphs[0]
        p.text = info
        p.font.size = Pt(14)
        p.font.color.rgb = COLORS['white']
        p.alignment = PP_ALIGN.CENTER
        p.font.name = '微软雅黑'

    # 日期
    date_box = slide.shapes.add_textbox(Inches(0), Inches(6.3), Inches(10), Inches(0.4))
    tf = date_box.text_frame
    p = tf.paragraphs[0]
    p.text = "2024年12月"
    p.font.size = Pt(12)
    p.font.color.rgb = COLORS['light_blue']
    p.alignment = PP_ALIGN.CENTER
    p.font.name = '微软雅黑'

def create_presentation():
    """创建完整的PPT演示文稿"""
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # 创建所有幻灯片
    create_cover_slide(prs)           # 第1页：封面
    create_toc_slide(prs)             # 第2页：目录
    create_profile_slide(prs)         # 第3页：个人简介
    create_performance_overview_slide(prs)  # 第4页：年度业绩概览
    create_sales_data_slide(prs)      # 第5页：销售数据分析
    create_customer_development_slide(prs)  # 第6页：客户开发情况
    create_key_customers_slide(prs)   # 第7页：重点客户维护
    create_market_expansion_slide(prs) # 第8页：市场拓展成果
    create_product_promotion_slide(prs) # 第9页：产品推广总结
    create_team_collaboration_slide(prs) # 第10页：团队协作与支持
    create_challenges_slide(prs)       # 第11页：工作中的挑战
    create_solutions_slide(prs)        # 第12页：解决方案与收获
    create_self_improvement_slide(prs) # 第13页：自我提升与学习
    create_next_year_plan_slide(prs)   # 第14页：明年工作计划
    create_thank_you_slide(prs)        # 第15页：致谢页

    return prs

if __name__ == "__main__":
    print("正在创建外贸业务员年终总结PPT模板...")
    prs = create_presentation()
    output_path = "/home/user/-JC-/外贸业务员年终总结PPT模板.pptx"
    prs.save(output_path)
    print(f"PPT模板已创建完成！")
    print(f"文件保存路径: {output_path}")
    print(f"共 {len(prs.slides)} 页")
