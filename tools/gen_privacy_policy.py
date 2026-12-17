# -*- coding: utf-8 -*-
"""生成《标贝声音转换 Android SDK 隐私政策》Word 版（供法务评审）。"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx_common import (new_doc, title, subtitle, h1, h2, body, blank,
                         table, caption, setup_page, add_page_number,
                         set_run_font, BODY_FONT, HEAD_FONT)

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "隐私政策-标贝声音转换SDK-V2.1.3.docx")

SZ = Pt(12)      # 正文小四
LINE = Pt(24)    # 行距
TSZ = Pt(10)     # 表格五号偏小

doc = new_doc()

# 页面：正文/合同类，左右收窄
sec = doc.sections[0]
sec.top_margin = Cm(2.54)
sec.bottom_margin = Cm(2.54)
sec.left_margin = Cm(2.6)
sec.right_margin = Cm(2.6)

# 页眉
hp = sec.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hr_ = hp.add_run("标贝声音转换 Android SDK 隐私政策（V2.1.3）")
set_run_font(hr_, BODY_FONT, Pt(9))
hp.runs[0].font.color.rgb = None
pPr = hp._p.get_or_add_pPr()
pbdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single"); bottom.set(qn("w:sz"), "4")
bottom.set(qn("w:space"), "1"); bottom.set(qn("w:color"), "999999")
pbdr.append(bottom); pPr.append(pbdr)


def B(text, indent=True, bold=False):
    return body(doc, text, indent=indent, bold=bold, size=SZ, line=LINE)


def H1(text):
    return h1(doc, text, size=SZ, font=HEAD_FONT, space_before=Pt(14))


def H2(text):
    return h2(doc, text, size=SZ)


def T(headers, rows, widths, cap=None):
    return table(doc, headers, rows, widths=widths, cap=cap)


# ============================ 标题
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
tp.paragraph_format.space_before = Pt(0)
tp.paragraph_format.space_after = Pt(4)
tp.paragraph_format.line_spacing = Pt(32)
r = tp.add_run("标贝声音转换 Android SDK")
set_run_font(r, BODY_FONT, Pt(18), bold=True)

tp2 = doc.add_paragraph()
tp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
tp2.paragraph_format.space_after = Pt(10)
tp2.paragraph_format.line_spacing = Pt(32)
r = tp2.add_run("隐私政策")
set_run_font(r, BODY_FONT, Pt(18), bold=True)

# 文档信息表
T(["项目", "内容"],
  [
      ["文档名称", "标贝声音转换 Android SDK 隐私政策"],
      ["文档版本", "V2.1.3"],
      ["生效日期", "2026 年 12 月 17 日"],
      ["适用产品", "标贝声音转换 Android SDK（Android）2.1.3 及以上版本"],
      ["制定部门", "【待填写】"],
      ["审批状态", "■ 法务评审中　□ 已批准　□ 已发布"],
      ["文档状态", "评审稿（法务评审用，非发布版）"],
  ],
  [3.4, 11.8])

blank(doc, Pt(6))
B("说明：本文档供法务评审使用。文中以【待填写】【待法务确认】标注的内容为需法务或业务确认的事项，"
  "汇总见附录二。评审通过后，本文档内容需同步至 SDK 内置文本、官网公示页面，三处保持一致。", indent=True)

# ============================ 前言
H1("前言")
B("标贝（青岛）科技有限公司（以下简称“我们”）是标贝声音转换 Android SDK（以下简称“本 SDK”）的开发者与运营者。"
  "我们深知个人信息对您的重要性，将严格遵守《中华人民共和国个人信息保护法》《中华人民共和国网络安全法》"
  "《中华人民共和国数据安全法》等法律法规的要求，本着合法、正当、必要和诚信的原则处理您的个人信息。")
B("本政策是本 SDK 单独制定的个人信息处理规则，不与标贝其他 APP、网站、小程序或 SDK 产品共用。"
  "请 APP 开发者（接入方）在集成前完整阅读，并在自身隐私政策中向最终用户明示本 SDK 的名称、"
  "开发者及个人信息处理规则。")
B("本政策适用于集成本 SDK 的 Android 应用的用户（以下简称“您”）。")

# ============================ 一
H1("一、我们如何收集和使用您的个人信息")
B("本 SDK 仅收集实现“实时声音转换”功能所必需的个人信息，具体如下：")

T(["信息类型", "具体内容", "是否敏感", "收集目的", "收集方式"],
  [
      ["语音音频信息",
       "用户麦克风采集的音频波形数据，采样率 16kHz、单声道、PCM 16bit",
       "是（敏感个人信息）",
       "将用户声音转换为指定目标音色",
       "用户点击“开始转换”后由 SDK 调用麦克风实时采集；或由接入方通过 sendAudio 传入"],
      ["网络状态", "当前网络是否可用、连接类型", "否",
       "判断网络可用性，避免无网络时发起请求", "系统 API 读取"],
      ["设备信息（可选）", "设备型号、系统版本号", "否",
       "兼容性适配与故障排查", "系统 API 读取"],
  ],
  [2.3, 4.0, 2.2, 3.2, 3.5],
  cap="表 1　个人信息收集清单")

blank(doc, Pt(4))
H2("（一）我们不会收集的信息")
B("本 SDK 不收集以下任何信息，也未申请对应权限：")
for t in ["1. MAC 地址、IMEI、MEID、IMSI、ICCID 等设备标识；",
          "2. 通讯录、通话记录、短信；",
          "3. 精确或粗略地理位置；",
          "4. 相册、图片、视频、文件；",
          "5. 已安装应用列表；",
          "6. 剪贴板内容；",
          "7. 用户账号、密码、身份证件信息。"]:
    B(t)

H2("（二）关于匿名统计与崩溃日志")
B("本 SDK 具备匿名统计与崩溃日志上报能力，用于功能使用频次统计与稳定性改进。"
  "为避免超范围收集，该能力默认关闭，须由接入方在向您告知并取得同意后，"
  "显式调用 BakerBaseConstants.setStatisticsEnabled(true) 或 setCrashReportEnabled(true) 方可开启。")
B("开启后上报的内容已最小化为 SDK 标识、SDK 版本号与错误信息，"
  "不包含应用包名、接入方 clientId 等可识别信息。")

# ============================ 二
H1("二、必要个人信息与可选个人信息")
B("我们按照最小必要原则，对个人信息作如下区分：")

T(["分类", "信息项", "是否必需", "用途", "您拒绝提供的后果"],
  [
      ["必要", "语音音频信息", "必需", "声音转换核心功能", "无法使用声音转换功能"],
      ["必要", "网络状态", "必需", "判断网络可用性", "无法建立与服务端的连接"],
      ["可选", "设备型号、系统版本", "可选", "兼容性适配、故障排查", "不影响任何功能使用"],
      ["默认关闭", "匿名统计信息", "可选", "功能使用频次统计", "不影响任何功能使用"],
      ["默认关闭", "崩溃日志", "可选", "稳定性改进", "不影响任何功能使用"],
  ],
  [2.2, 3.4, 1.9, 3.6, 4.1],
  cap="表 2　必要与可选个人信息")

blank(doc, Pt(4))
B("对于可选个人信息，您有权拒绝提供，拒绝后不影响声音转换以外功能的使用。")

# ============================ 三
H1("三、音频信息的处理规则")
B("语音音频属于敏感个人信息，我们采取下列处理规则：")
B("1. 采集：仅在您主动点击“开始转换”并授予录音权限后，SDK 才启动麦克风采集。"
  "单次录音默认上限 60 秒，可通过 setMaxRecordDuration 调整。")
B("2. 传输：音频以流式方式通过 wss://（TLS 加密）传输至标贝云端声音转换服务。")
B("3. 处理：服务端仅执行音色转换算法，转换完成后立即丢弃原始音频，不落盘存储。")
B("4. 返回：转换后的音频实时返回给 APP，由 APP 播放或保存。")
B("5. 留存：服务端仅保留必要的请求日志（含 traceId、时间戳、错误码），"
  "留存期限不超过 30 日，用于故障排查与安全审计，到期自动删除。")

# ============================ 四
H1("四、我们如何共享、转让、公开披露您的个人信息")
B("（一）共享：我们不会向任何第三方共享您的个人信息。")
B("（二）转让：我们不会将您的个人信息转让给任何公司、组织或个人。")
B("（三）公开披露：我们不会公开披露所处理的个人信息。")
B("（四）例外情形：仅在法律法规明确要求，或司法机关、行政机关依法提出要求时，"
  "我们依法提供必要信息，并记录提供情况。")

# ============================ 五
H1("五、我们如何保护您的个人信息")
B("（一）传输安全：全链路使用 WSS / TLS 加密，禁用明文流量传输。")
B("（二）存储最小化：原始音频不落盘长期存储，处理完毕即丢弃。")
B("（三）访问控制：服务端实行最小权限访问控制，操作留痕审计。")
B("（四）日志脱敏：SDK 调试日志默认关闭，正式包不输出音频内容与请求参数。")
B("（五）安全事件处置：发生个人信息安全事件时，按《个人信息安全事件应急预案》处置，"
  "并在法定时限内告知接入方与监管部门。")

# ============================ 六
H1("六、您的权利")
B("在个人信息处理活动中，您依法享有以下权利：")

T(["权利", "行使方式"],
  [
      ["知情权", "查阅本政策及 APP 内的 SDK 信息公示"],
      ["决定权", "通过 APP 的隐私设置开关，决定是否同意本 SDK 处理个人信息"],
      ["撤回同意", "撤销录音权限，或调用 setPrivacyPolicyAgreed(false)，SDK 将立即停止采集与请求"],
      ["停止录音", "调用 stopAndReleaseRecord() 即时释放麦克风"],
      ["查询、复制、更正、删除", "通过本政策第十条的联系方式向我们提出，我们将在 15 个工作日内答复"],
      ["投诉举报", "向监管部门投诉，或通过第十条联系方式向我们投诉"],
  ],
  [3.6, 11.6],
  cap="表 3　用户权利及行使方式")

blank(doc, Pt(4))
B("您撤回同意后，我们将不再处理相应的个人信息，但不影响撤回前基于您的同意已进行的处理活动的效力。")

# ============================ 七
H1("七、未成年人保护")
B("本 SDK 不面向未成年人单独提供服务。若接入方的产品面向不满十四周岁的未成年人，"
  "应由接入方取得其监护人的单独同意，并采取更严格的保护措施。我们不会主动收集未成年人的个人信息。")

# ============================ 八
H1("八、定向推送与个性化推荐")
B("本 SDK 不具备定向推送、个性化推荐、广告投放能力，不会基于您的信息构建用户画像，"
  "也不会向您展示或推送任何个性化内容。SDK 代码中不存在推送通道、广告 SDK 或推荐算法。")

# ============================ 九
H1("九、本政策的更新")
B("本政策发生重大变更时，我们将在 SDK 下载页、文档仓库及官网同步更新，"
  "并通过版本号与更新日期标注。重大变更包括：")
B("1. 个人信息处理目的发生变化；")
B("2. 处理的个人信息类型增加；")
B("3. 对外共享、转让的对象发生变化；")
B("4. 您行使权利的方式发生重大变化。")
B("接入方应在新版本发布后 30 日内完成自身隐私政策的同步更新。")

# ============================ 十
H1("十、如何联系我们")
B("如您对本政策或个人信息处理有任何疑问、意见或投诉，可通过以下方式联系我们：")

T(["项目", "内容"],
  [
      ["公司名称", "标贝（青岛）科技有限公司"],
      ["个人信息保护负责人", "【待填写】"],
      ["电子邮箱", "privacy@data-baker.com"],
      ["联系电话", "【待填写】"],
      ["通信地址", "【待填写】"],
      ["答复时限", "15 个工作日"],
  ],
  [4.6, 10.6],
  cap="表 4　联系方式")

# ============================ 附录一
H1("附录一：SDK 权限清单")
B("本 SDK 申请的系统权限如下：")

T(["权限名称", "是否必需", "使用目的", "申请时机", "拒绝后果"],
  [
      ["android.permission.INTERNET", "必需",
       "与标贝云端建立加密连接、完成鉴权与音频上行", "安装时由系统授予，无需动态申请",
       "无法使用声音转换"],
      ["android.permission.RECORD_AUDIO", "必需",
       "采集用户语音，用于声音转换", "仅在用户点击“开始转换”时动态申请",
       "返回错误码 19180003，声音转换不可用，其他功能不受影响"],
  ],
  [5.6, 1.6, 3.1, 3.0, 2.1],
  cap="表 5　SDK 权限清单")

blank(doc, Pt(4))
B("本 SDK 不申请 READ_PHONE_STATE、WRITE_EXTERNAL_STORAGE、READ_EXTERNAL_STORAGE、"
  "ACCESS_FINE_LOCATION、READ_CONTACTS、QUERY_ALL_PACKAGES 等权限。")

# ============================ 附录二
H1("附录二：待法务确认事项")
B("以下事项需法务或业务确认后定稿：")

T(["序号", "事项", "当前表述", "需确认内容"],
  [
      ["1", "数据留存期限", "请求日志留存不超过 30 日",
       "是否符合业务实际与法定要求，是否需要缩短"],
      ["2", "答复时限", "15 个工作日",
       "是否与客服/法务实际处理能力匹配，是否需延长"],
      ["3", "个人信息保护负责人", "【待填写】", "确定姓名、职务及对外披露方式"],
      ["4", "联系电话与通信地址", "【待填写】", "确定公开的联系方式"],
      ["5", "公司主体信息", "标贝（青岛）科技有限公司", "确认签约/披露主体名称是否需加注册地址"],
      ["6", "匿名统计与崩溃日志", "默认关闭，接入方显式开启",
       "是否需要保留该能力，或建议彻底移除"],
      ["7", "未成年人条款", "不面向未成年人单独提供服务",
       "是否需要补充十四周岁以下的单独同意流程"],
      ["8", "跨境传输", "本政策未涉及",
       "确认是否存在数据出境情形，是否需要补充"],
      ["9", "适用法律与争议解决", "本政策未约定",
       "是否需补充适用法律、争议解决条款"],
  ],
  [1.2, 3.4, 5.0, 5.6],
  cap="表 6　待确认事项")

# ============================ 附录三
H1("附录三：修订记录")

T(["版本", "日期", "修订内容", "修订人"],
  [
      ["V2.1.3", "2026-12-17", "首次发布独立 SDK 隐私政策；明确不收集 MAC/IMEI；"
                                "补充必要/可选信息区分；删除个性化推荐表述", "【待填写】"],
  ],
  [2.2, 2.6, 8.4, 2.0],
  cap="表 7　修订记录")

# ============================ 落款
blank(doc, Pt(16))
for txt in ["标贝（青岛）科技有限公司"]:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.line_spacing = Pt(24)
    p.paragraph_format.right_indent = Pt(24)
    r = p.add_run(txt)
    set_run_font(r, BODY_FONT, SZ)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p.paragraph_format.line_spacing = Pt(24)
p.paragraph_format.right_indent = Pt(24)
r = p.add_run("2026 年 12 月 17 日")
set_run_font(r, BODY_FONT, SZ)

doc.save(OUT)
print("saved:", OUT)
