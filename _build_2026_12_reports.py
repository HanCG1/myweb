# -*- coding: utf-8 -*-
"""生成 2026年12月 补齐用的周报（样式复刻 weekly-2026-11-01.html，结构同 11 月各周）"""
import io, os, re

BASE = r'D:\学习\一年级'
TPL = os.path.join(BASE, 'weekly', 'weekly-2026-11-01.html')
OUT = os.path.join(BASE, 'weekly')

with io.open(TPL, encoding='utf-8') as f:
    tpl = f.read()
style = re.search(r'<style>.*?</style>', tpl, re.S).group(0)
FAVICON = re.search(r'<link rel="icon".*?>', tpl, re.S).group(0)


def ov(name, width, cls, num, sub):
    fill = 'ov-fill' + (' ' + cls if cls else '')
    return ('<div class="ov-row"><span class="ov-name">%s</span><div class="ov-main"><div class="ov-bar">'
            '<div class="%s" style="width:%d%%"></div></div><div class="ov-num">%s</div></div></div>'
            '<div class="ov-sub">%s</div>') % (name, fill, width, num, sub)


def bars(items, scale):
    out = []
    for label, val, cls in items:
        h = max(3, int(round(val / float(scale) * 175)))
        c = 'bar' + (' ' + cls if cls else '')
        out.append('<div class="bar-col"><div class="%s" style="height:%dpx"></div>'
                   '<span class="bar-num">%s</span><span class="bar-label">%s</span></div>'
                   % (c, h, val, label))
    return '<div class="chart">' + ''.join(out) + '</div>'


def sleep_block(dots, note):
    # 21:00 = 0% ; 22:30 = 100%  (minute = 相对 21:00 的分钟数)
    html = ['<div class="sleep"><div class="yline" style="bottom:0;"><span>21:00</span></div>',
            '<div class="yline" style="bottom:33%;"><span>21:30</span></div>',
            '<div class="yline" style="bottom:67%;"><span>22:00</span></div>',
            '<div class="yline" style="bottom:100%;"><span>22:30</span></div>']
    pts = []
    n = len(dots)
    for i, (label, minute) in enumerate(dots):
        left = 6 + (88.0 / max(1, n - 1)) * i if n > 1 else 50
        bottom = min(100, minute / 90.0 * 100)
        html.append('<div class="dot" style="left:%.1f%%;bottom:%.1f%%;"><span class="t">%s</span></div>'
                    % (left, bottom, label))
        pts.append('%.1f,%.1f' % (left, 100 - bottom))
    if pts:
        html.insert(4, '<svg class="sleep-line" viewBox="0 0 100 100" preserveAspectRatio="none">'
                       '<polyline fill="none" stroke="rgba(35,131,226,.7)" stroke-width="1" points="%s"/></svg>'
                       % ' '.join(pts))
    html.append('<div class="goal" style="bottom:0;"></div><div class="goal-tag">目标21:00</div></div>')
    html.append('<p style="font-size:12px;color:var(--sub);margin-top:42px;">%s</p>' % note)
    return ''.join(html)


def hab(keep, fix):
    return ('<div class="hab"><div class="card keep"><h4>保持项</h4><ul>%s</ul></div>'
            '<div class="card fix"><h4>待改进项</h4><ul>%s</ul></div></div>'
            % (''.join('<li>%s</li>' % x for x in keep), ''.join('<li>%s</li>' % x for x in fix)))


def weak(cards):
    out = []
    for c in cards:
        out.append('<div class="weak-card %s"><h4>%s%s</h4><p>%s</p><div class="why"><b>根本原因：</b>%s</div></div>'
                   % (c['cls'], c['h'], c['badge'], c['p'], c['why']))
    return '<div class="weak">' + ''.join(out) + '</div>'


def obs(items):
    out = []
    for i, (h, x, b, j) in enumerate(items):
        out.append('<div class="ins"><h4>%02d %s</h4>'
                   '<div class="row"><span class="k">现象</span><span>%s</span></div>'
                   '<div class="row"><span class="k">本质</span><span>%s</span></div>'
                   '<div class="row"><span class="k">建议</span><span>%s</span></div></div>' % (i + 1, h, x, b, j))
    return ''.join(out)


def todo(items):
    out = []
    for p, t in items:
        out.append('<li><span class="p %s">%s</span><span>%s</span></li>' % (p.lower(), p, t))
    return '<div class="card"><ul class="todo">' + ''.join(out) + '</ul></div>'


def build(*a):
    ci = next(i for i, x in enumerate(a) if isinstance(x, str) and x.startswith('<div class="chart">'))
    head, tail = a[:ci], a[ci + 1:]
    fn, title, pill, small, meta, summary, ovs = head[:7]
    chart_title = head[7]
    chart_html = a[ci]
    (chart_note, sleep_title, sleep_note_html, keep, fix, weaks,
     highlights, obs_items, todo_items, advice, foot) = tail
    body = []
    body.append('<div class="head"><h1>%s <span class="pill">%s</span><small>%s</small></h1><div class="meta">%s</div></div>'
                % (title, pill, small, meta))
    body.append('<div class="summary"><div class="tag">核心结论</div><p>%s</p></div>' % summary)
    body.append('<div class="sec-title"><span class="no">1</span>任务完成概览<small>%s</small></div>' % chart_title)
    body.append('<div class="card">%s</div>' % ''.join(ovs))
    body.append('<div class="sec-title"><span class="no">2</span>学习节奏与量化</div>')
    body.append('<div class="card">%s<p style="font-size:12px;color:var(--sub);margin-top:18px;">%s</p></div>'
                % (chart_html, chart_note))
    body.append('<div class="sec-title"><span class="no">3</span>睡眠记录<small>%s</small></div>' % sleep_title)
    body.append('<div class="card">%s</div>' % sleep_note_html)
    body.append('<div class="sec-title"><span class="no">4</span>习惯状态观察<small>保持 / 待改进</small></div>')
    body.append(hab(keep, fix))
    body.append('<div class="sec-title"><span class="no">5</span>知识薄弱点分析<small>掌握扎实 / 易错点 / 根本原因</small></div>')
    body.append(weak(weaks))
    body.append('<div class="sec-title"><span class="no">6</span>亮点进步<small>值得具体表扬</small></div>')
    body.append('<div class="card"><ul class="plain-list">%s</ul></div>'
                % ''.join('<li>%s</li>' % x for x in highlights))
    body.append('<div class="sec-title"><span class="no">7</span>深层观察<small>现象 → 本质 → 建议</small></div>')
    body.append(obs(obs_items))
    body.append('<div class="sec-title"><span class="no">8</span>下阶段改进计划<small>对应薄弱点 · 量化落地</small></div>')
    body.append(todo(todo_items))
    body.append('<div class="advice"><div class="tag">给家长的一条建议</div><p>%s</p></div>' % advice)
    body.append('<div class="foot">%s<br><a href="../index.html">← 返回学习档案</a></div>' % foot)

    html = ('<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            '<title>%s</title>\n%s\n%s\n</head>\n<body><div class="wrap">\n%s\n</div></body></html>\n'
            % (title, FAVICON, style, '\n'.join(body)))
    path = os.path.join(OUT, fn)
    with io.open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('WROTE', path, len(html))


# ============ 第14周 11.30-12.06 ============
ovs14 = [
    ov('语文', 85, '', '<b>4 场全对 · 默写 100 分</b>',
       '12/1、12/2 听写各 4 组全部满分；12/3 默写《金木水火土》100 分；周末 30 词注音错 3 处（全是 b 写成 d：本子／本人／不可）。'),
    ov('数学', 70, '', '<b>课堂 3 次全对 · 单页错 7 题</b>',
       '课堂口算／听算 12/1、12/2、12/3 三次全对；家里单页 12/1 错 1 题（5+8→16）＋1 题不会，12/5 错 6 题（加减号 4、漏题 1）。'),
    ov('用时', 100, 'err', '<b>80 → 90 → 150 分钟</b>',
       '12/1 19:10-20:30 收工；12/2 19:45-21:15；12/3 19:00-21:30，其中一张单页耗 52 分钟。三天递增，周末两张单页各约 30 分钟。'),
    ov('睡眠', 100, 'err', '<b>3/3 晚超时</b>',
       '12/1、12/2 均为 21:40 入睡；12/3 22:10。12/4-12/6 未反馈。'),
    ov('阅读', 30, 'err', '<b>2/7 天</b>（都在 21:00 之后）',
       '12/1 上床后看约 40 分钟、12/2 约 20 分钟——阅读没有挤掉作业，挤掉的是睡眠。'),
    ov('纪律', 20, 'err', '<b>1 起 · 已教育</b>',
       '刘老师反馈：12/1、12/2 连续两天放学后在教室里私拿老师桌上的小零食吃，家长回家严肃教育。'),
]

sleep14 = sleep_block(
    [('12/1', 40), ('12/2', 40), ('12/3', 70)],
    '三晚全部超过 21:00，且一晚比一晚晚：21:40 → 21:40 → 22:10。更值得注意的是 12/1、12/2 那 40 分钟／20 分钟的“睡前看书”——它是阅读，却发生在 21:00 关灯之后。12/4-12/6 入睡时间未反馈。')

build('weekly-2026-12-06.html', '学习周报', '第14周', '韩长歌 · 一年级', '11.30 — 12.06（12月第1周）',
      '这一周学业能力没有掉队：听写、默写、口算、听算几乎场场全对，12/3 默写 100 分。但<b>作业用时从 80 分钟涨到 90、再到 150 分钟，入睡从 21:40 一路推到 22:10，连续三晚超时</b>；周末两张单页各 30 分钟仍错 6 题。再加上 11/30 手抄报拖到深夜、害得 12/1 第一节语文课犯困，本周的真实主线不是“学不会”，而是<b>能力撑得住、节奏撑不住</b>。另有一件事必须正面处理：12/1、12/2 连续两天私拿老师桌上的零食（刘老师反馈，已教育）。',
      ovs14,
      '按学科统计 · 12/4（周五）无记录，其余按家长逐日反馈与作业照片',
      '7 天里 4 天有完整记录（12/1、12/2、12/3 逐日＋12/5-6 周末合并）；12/4 空白，11/30 只留下“手抄报太晚”一条。',
      bars([('12/1', 80, ''), ('12/2', 90, 'warn'), ('12/3', 150, 'err')], 150),
      '作业用时是本周唯一一条“越长越糟”的曲线：80 → 90 → 150 分钟。12/3 一张单页 52 分钟，第一大题 36 道计算占去大半。同期听写、默写、口算全部满分——说明时间不是花在“不会”上，是花在“走走停停”上。阅读 2 天、睡眠超时 3 晚、单页错 7 题，是同一件事的三个侧面。',
      '目标21:00入睡 · 3 晚全部超时',
      sleep14,
      ['听写、默写、口算、听算四项几乎场场全对，知识面没有塌',
       '12/1 作业 80 分钟收工，比 11 月“用时较长、催多遍”已明显收短',
       '12/5 周末语文 5 项＋数学 3 项全部交齐，纸飞机折了 2 架并自创图案',
       '12/2 破十法 8 道全对，分合图＋“10−9”竖式＋加回单根数三步齐全',
       '12/5 新题型“1~10 十个数填 ( )−( )=( )−( )”讲一遍就能迁移'],
      ['作业用时三天递增 80→90→150，12/3 一张单页耗 52 分钟',
       '入睡连续三晚后移，21:40→22:10；12/1、12/2 上床后又看书 40／20 分钟',
       '家里单页错 6 题而课堂全对——“没人盯时不检查”这条没变',
       '11/30 手抄报拖到深夜，直接导致 12/1 第一节语文课犯困；12/4 整天无记录',
       '12/1、12/2 连续两天私拿老师桌上零食（刘老师反馈）',
       '家长自评：缺乏自主性、要催很多遍；练字不先看占格就落笔'],
      [{'cls': 'ok', 'h': '听写与默写', 'badge': '<span style="font-size:11px;background:#389E0D;color:#fff;padding:1px 8px;border-radius:10px;">掌握扎实</span>',
        'p': '12/1、12/2 听写各 4 组全对；12/3 默写《金木水火土》100 分；12/2 破十法 8 道全对、12/3 听算 20 题全对。',
        'why': '课堂有明确结束信号、有老师即时批改，她在这个场景里能把动作走完——能力在，缺的是没人盯着时的同一套动作。'},
       {'cls': 'hot', 'h': '作业效率（用时）', 'badge': '<span style="font-size:11px;background:#C93C40;color:#fff;padding:1px 8px;border-radius:10px;">本周最突出</span>',
        'p': '80 → 90 → 150 分钟，三天递增；12/3 一张单页 52 分钟，第一大题 36 道计算占去大半。',
        'why': '没有“一页一收口”的动作：一页做一半就换手、走神，时间被切碎，不是被内容占满。'},
       {'cls': 'hot', 'h': '睡眠后移', 'badge': '<span style="font-size:11px;background:#C93C40;color:#fff;padding:1px 8px;border-radius:10px;">连续 3 晚</span>',
        'p': '21:40、21:40、22:10；12/1、12/2 上床后还看了 40／20 分钟书。',
        'why': '关灯时间由“作业做完”决定，不由钟点决定；阅读又被安排在 21:00 之后，成了压垮作息的最后一块。'},
       {'cls': 'hot', 'h': '粗心与漏题', 'badge': '<span style="font-size:11px;background:#C93C40;color:#fff;padding:1px 8px;border-radius:10px;">连续复现</span>',
        'p': '12/5 两张单页错 6 题（加减号 4、漏题 1）；12/1“5+8”写成 16。',
        'why': '“先圈符号、逐题点数”这套程序只在学校执行；家里缺检查环节，错因就一直重复。'},
       {'cls': 'plain', 'h': '行为边界', 'badge': '<span style="font-size:11px;background:#D9D9D6;color:#333;padding:1px 8px;border-radius:10px;">需正面处理</span>',
        'p': '刘老师反馈 12/1、12/2 连续两天放学后在教室私拿老师桌上零食，家长已严肃教育。',
        'why': '这不是“偷”的道德问题，是“教室里的东西”与“我的东西”没分清；这个年龄需要明确规则＋可执行的动作，而不是重复讲道理。'},
       {'cls': 'plain', 'h': '阅读排位', 'badge': '<span style="font-size:11px;background:#D9D9D6;color:#333;padding:1px 8px;border-radius:10px;">结构性缺口</span>',
        'p': '2/7 天，且两天都发生在 21:00 上床之后。',
        'why': '阅读排在作业后面；作业一长，阅读就直接转进睡眠时间里——它不是没时间，是没位置。'}],
      ['12/1 作业 80 分钟收工，明显比 11 月收短',
       '12/1、12/2 听写各 4 组全对；12/3 默写 100 分',
       '12/2 破十法 8 道全对：分合图、竖式、加回三步齐全',
       '12/1、12/2、12/3 课堂口算／听算三次全对',
       '12/5 周末 8 项作业全部交齐',
       '12/5 纸飞机 2 架自创“航天宇宙”“猫咪”图案，机翼对称、折痕清楚',
       '12/5 新题型讲一遍就会，还能自己往下推'],
      [('用时 80→90→150：不是题变多，是没有“收口”动作',
        '同样的题型、同样的量，12/1 用 80 分钟，12/3 用 150 分钟。',
        '“做完这张纸”没有变成一个有边界的任务，孩子就没有停下来的信号，只能做到“家长说停”。',
        '给每张纸一个结束条件（计时器 25 分钟一段、一段结束就报数），让“做完”由她自己宣布。'),
       ('睡眠是链条，不是一个点',
        '21:40→22:10，同时 12/1、12/2 上床后还在看书。',
        '熄灯时间被“作业结束”牵着走；上床后的阅读没有结束信号，于是越读越晚。',
        '把链条拆成三个钟点：20:40 洗漱、21:00 关灯、阅读放 20:00-20:20。关灯到点即停，不评价、不批评。'),
       ('课堂全对、家里错 6 题：检查机制在家不存在',
        '12/5 两张单页错 6 题，同一周课堂全部满分。',
        '学校的“批改—订正”是外部闭环，家里没有这一环，孩子自然省掉了检查。',
        '家里只做一件事：写完让她自己逐题点数并圈符号，家长只抽查一页，不当场逐题纠。'),
       ('零食事件：不是品德问题，是边界没划出来',
        '连续两天放学后在教室拿老师桌上的零食。',
        '一年级孩子对“公共空间里的东西”没有所有权概念，讲“不能偷”太抽象，她记不住。',
        '给一条可执行规则：“教室里的东西，先问老师”；每天出门前一句提醒，本周零复现就算过。'),
       ('“缺乏自主性”这个判断，要落到动作上',
        '家长总结：要催很多遍才去写，练字不先看占格就落笔。',
        '催促越多次，启动权越在孩子之外；她只需要学会“等人催”，不需要学会“自己开始”。',
        '把启动做成固定动作：18:30 闹钟响→坐到桌前→把当科作业摊开；家长只说一次，之后不重复。')],
      [('P1', '<b>结束时点：</b>每张纸 25 分钟一段，到段就报数；整晚目标 ≤90 分钟，连续 3 天达标。'),
       ('P1', '<b>睡眠硬边界：</b>20:40 洗漱、21:00 关灯；阅读挪到 20:00-20:20，目标 ≥3 晚准点并逐日记录。'),
       ('P2', '<b>符号与漏题：</b>每题先圈符号出声读，做完逐题点数；目标连续 5 天单页零符号错、零漏题。'),
       ('P2', '<b>错题登记：</b>每天作业后 3 分钟记 1-2 道（原题／错因／正确做法），周日复盘 10 分钟。'),
       ('P3', '<b>行为边界：</b>“教室里的东西先问老师”，每早一句提醒，本周零复现。'),
       ('P3', '<b>练字先看占格：</b>落笔前指一遍四格与中线；每周只纠一个笔画（本周：横折钩）。')],
      '这一周请把注意力从“题做完没有”换成<b>“几点结束”</b>。她自己没有停下来的信号，您就是那个信号——但信号要固定成钟点，而不是固定成催促。另外零食那件事，建议不再当众重复批评：规则说一次、动作给一个（先问老师），然后看她做到没有。做到就夸这一件事本身，比夸“你真懂事”有用得多。',
      '数据来源：家长 12 月逐日反馈 · 12/1-12/5 作业照片 · 成长记录<br>本页为 第14周周报（11.30-12.06）')


# ============ 第15周 12.07-12.13 ============
ovs15 = [
    ov('语文', 80, '', '<b>4 场全对 · 拼音错 3 处</b>',
       '12/8 默写＋词语听写全对；12/9 听写默写大赛 100 分（书写 A）；12/10 第 12、13 组全对；12/12 24 字拼音错 3 处（声调 2、z/c 1）。'),
    ov('数学', 75, '', '<b>单页错题 6 → 2 → 1 → 0</b>',
       '12/7 错 6 题、12/9 错 2 题、12/10 全卷只错 1 处、12/12 两页零错；12/8 手写 26 道全对，课堂听算两页全√。'),
    ov('练字', 70, '', '<b>5 天</b>（3 天有照片）',
       '12/7 同步写字 6 字＋新字 6 个；12/10 四页；12/12 一页 11 字各 7 遍。12/8、12/9 反馈完成但无照片。'),
    ov('阅读', 0, 'err', '<b>0/7 天</b>',
       '本周无任何阅读记录（含亲子阅读），12/7-12/13 均未反馈。'),
    ov('睡眠', 0, 'err', '<b>本周无记录</b>',
       '12/7-12/13 入睡时间全部未反馈，无法判断是否回到 21:00。'),
    ov('记录率', 85, '', '<b>6/7 天</b>',
       '12/11（周五）布置与反馈都未收到；12/12-13 周末合用一日键。'),
]

sleep15 = sleep_block([], '本周入睡时间一次都没有反馈。前两周已经出现过“21:40→22:10”的后移链条，这一周连记录都断了——没有记录就无法判断是改善了还是继续后移，请从今晚起每晚记一句（准点／超时几分钟即可）。')

build('weekly-2026-12-13.html', '学习周报', '第15周', '韩长歌 · 一年级', '12.07 — 12.13（12月第2周）',
      '本周是“改错见效周”：12/7 一张双面单页错 6 题，12/8 同类 26 道零错，“每题说出过程”当天生效；12/9 听写默写大赛 <b>100 分、书写 A 等</b>；12/10 两张单页全卷只错 1 处；12/12 周末数学两页、口算 20 题全对。学业线明确向上。但三条新线索同时浮出：①拼音从“b/d 看反方向”扩到 <b>z/c 混淆与声调错</b>；②数学错因从“符号方向”转到 <b>被减数·减数·差三者关系</b>；③<b>阅读整周 0 天、睡眠整周无记录</b>——习惯线在往下走。',
      ovs15,
      '按学科统计 · 12/11（周五）无记录，12/12-13 周末合并',
      '7 天里 6 天有记录（12/11 空白）；每天任务、提醒、完成总结、反馈卡片均已同步入档。',
      bars([('12/7', 6, 'warn'), ('12/9', 2, 'warn'), ('12/10', 1, 'warn'), ('12/12', 0, ''), ('阅读', 0, 'err')], 6),
      '单页错题从 6 题压到 0 只用了 5 天，这是本周最硬的一条成绩；它靠的是“每题说出过程”这个动作，不是运气。同一条图表里阅读是 0、睡眠无记录——学业在冲，习惯在退，这是本周最需要看清的落差。',
      '目标21:00入睡 · 本周无任何记录',
      sleep15,
      ['“每题说过程”当天见效：12/7 错 6 题，12/8 同类 26 道零错',
       '12/9 听写默写大赛 100 分、书写等级 A；看图列式 7 题、比大小 18 对、提升练 9 空全对',
       '12/10 两张单页全卷只错 1 处（仅符号方向），其余含看图列式与应用题全对',
       '12/12 数学两页零错，还自己写下“12+5=17”的推理',
       '组词都是真词：工人·木工、工厂·厂子、大门·门口、山水·水田、木马·木耳',
       '12/10 主动竞选情景剧“小鸟（裁判主持）”，自己背台词、照老师红笔逐个抠动作',
       '12/12 “风”的横斜钩连续两天对，“鸟”的竖折折钩到位，“门”笔顺页写出“丶 丨 门 3”'],
      ['拼音两项待治：z/c 混（中→cháng，家长定为重点）＋声调（虫 chōng、卫 wěi）',
       '数学“被减数·减数·差三者关系”家长点名要巩固，但具体错题尚未指认',
       '“声音有点儿小”第三次被点名：12/8 讲故事、12/9 起《小小的船》连排三次朗读',
       '标点：12/8 刚补齐，12/12 古诗抄两遍又把“小时不识月”后的逗号写成句号',
       '漏题与漏十位：12/9 “10+7”写成 3、课本 100 页漏 1 题（第三次复现）',
       '古诗 7 个难字只能标拼音（呼、盘、疑、瑶、镜、青、端）',
       '阅读 0 天、睡眠无记录；12/11 整天空白'],
      [{'cls': 'ok', 'h': '听写与默写', 'badge': '<span style="font-size:11px;background:#389E0D;color:#fff;padding:1px 8px;border-radius:10px;">掌握扎实</span>',
        'p': '12/8 全对、12/9 大赛 100 分（书写 A）、12/10 两组全对；标点在 12/8、12/9 两场都写齐。',
        'why': '字词已经进入“稳”的区间：12/5 拼音栽过的“本子／本人／不可”，12/10 写词全对——错的只在注音，不在字。'},
       {'cls': 'ok', 'h': '计算过程', 'badge': '<span style="font-size:11px;background:#389E0D;color:#fff;padding:1px 8px;border-radius:10px;">已见效</span>',
        'p': '12/7 错 6 题 → 12/8 同类 26 道零错 → 12/10 只错 1 处 → 12/12 零错。',
        'why': '“每题说出过程再落笔”把内隐的步骤外化了：说得出，就不会写回被减数、也不会取近邻数。'},
       {'cls': 'hot', 'h': '拼音两条线', 'badge': '<span style="font-size:11px;background:#C93C40;color:#fff;padding:1px 8px;border-radius:10px;">新增重点</span>',
        'p': 'z/c 混：中写成 cháng（应 zhōng）；声调：虫 chōng（应 chóng）、卫 wěi（应 wěi，另一页对）。',
        'why': '这是两种病：b/d 是“看反了形状”（视觉），z/c 是“听成了另一个音”（听觉）。同一种提醒对后者无效。'},
       {'cls': 'hot', 'h': '被减数·减数·差', 'badge': '<span style="font-size:11px;background:#C93C40;color:#fff;padding:1px 8px;border-radius:10px;">待指认</span>',
        'p': '家长反馈“已知减数和差求被减数，错用了减法”；但交回的第58页同题型她填了 17（正确），还在空白处写了“12+5=17”。',
        'why': '若确实发生，根因是单一模板“大数−小数＝剩下的”：题目挖空的是被减数，她仍去减。'},
       {'cls': 'hot', 'h': '表达音量', 'badge': '<span style="font-size:11px;background:#C93C40;color:#fff;padding:1px 8px;border-radius:10px;">第三次点名</span>',
        'p': '12/8 讲《司马光砸缸》主动举手、故事完整但声音小；12/9 起《小小的船》朗读连排三次，老师明说下周听课。',
        'why': '不是不会说，是从没练过“对 3 米外的人说”；音量是需要肌肉训练的，讲道理无效。'},
       {'cls': 'plain', 'h': '抄写完整度（标点与漏题）', 'badge': '<span style="font-size:11px;background:#D9D9D6;color:#333;padding:1px 8px;border-radius:10px;">反复</span>',
        'p': '12/8 标点刚补齐、12/9 全对，12/12 古诗两遍却都把逗号写成句号；12/9 漏十位 1、课本漏 1 题。',
        'why': '“抄完数一遍”这个动作没有固定下来；一旦换题型（默写→抄写），旧习惯就回潮。'}],
      ['12/9 听写默写大赛 100 分、书写等级 A',
       '12/8 同类题 26 道零错（前一天错 6 题）',
       '12/7 规律题自己说出“十几减 9 的结果等于 1 加几”',
       '12/9 看图列式 7 题、比大小 18 对、提升练 9 空全对',
       '12/10 主动竞选情景剧“小鸟裁判”，自己背台词、一遍遍练动作',
       '12/12 数学两页零错、口算 20 题全红勾',
       '12/12 三个写字老问题同时松动：“风”横斜钩、“鸟”竖折折钩、“门”第一笔的点'],
      [('“每题说过程”为什么当天就见效',
        '12/7 错 6 题，12/8 同类 26 道全对，12/10 只错 1 处，12/12 零错。',
        '她的错不在不会算，而在“跳步”：步骤在脑子里没走完，答案就靠最近见过的那个数。说出来＝把步骤搬到了外面，能听见，就能被自己发现。',
        '这套动作至少保持到期末，别因为一天全对就撤掉；下一步从“说过程”升级到“说完自己验一遍”。'),
       ('拼音两个错，性质完全不同',
        '“中”写成 cháng（z/c 混）；“虫”写成 chōng、“卫”写成 wěi（声调）。',
        'b/d 是看反形状（视觉镜像），z/c 是把一个音听成另一个音（听觉分辨）。用“看仔细”去治 z/c，等于用错药。',
        '分两路：z/c 做“听音辨声母”（家长报字、她只写 z 或 c，1 分钟/天）；声调做“读一遍、标一遍、查一遍”（5 字/天）。'),
       ('错因从“符号”转到“关系”，说明题在升级',
        '12/5、12/7 是加减号看反；12/12 变成“被减数、减数、差”的角色混淆。',
        '“粗心”这个标签正在掩盖真实变化：题型从“算”转向“反推”，她需要的是角色意识，不是更仔细。',
        '把“粗心”这个词从家里停用；改问“你求的是谁？”，这一问比十句“看仔细”有效。'),
       ('“声音小”第三次被点名：这不是态度，是没练过',
        '12/8 讲故事声音小；12/9、12/12、12/14《小小的船》朗读连排三次。',
        '她在熟人面前说话没问题，缺的是“把声音送到远处”的经验；教室里没有人教过她“送到最后一排”。',
        '每天 1 分钟“对 3 米外说”：站直、抬头、看人，家长站到客厅另一头，听不清就重来一次。'),
       ('阅读 0 天、睡眠无记录：没有检查点的项目必然消失',
        '本周阅读 0 天、入睡时间一次都没记；同期作业量其实不大。',
        '这两项都不产生“被批改”的结果，也就没有外部压力；一忙就滑掉，滑掉也没有人发现。',
        '给它们各挂一个可见的点：阅读固定在 20:00-20:20（5 分钟也算），睡眠每晚记一句“准点／超时几分钟”。')],
      [('P1', '<b>拼音分两路：</b>z/c 听音辨声母 1 分钟/天（中、草、早、走、字）；声调 5 字/天“读—标—查”，目标一周内“中”不再写错。'),
       ('P1', '<b>三者关系：</b>每天 5 道反推题（□−6=7、□−8=5…），先答“求的是谁、用加还是减”再动笔，本周凑满 30 道。'),
       ('P2', '<b>朗读音量：</b>每天 1 遍“对 3 米外说”，《小小的船》读到客厅另一端听得清，为听课做准备。'),
       ('P2', '<b>抄写核对：</b>抄完先数标点（几个逗号、几个句号），再逐题点数防漏；目标连续 3 次抄写零标点错。'),
       ('P3', '<b>阅读归位：</b>20:00-20:20 固定，5 分钟也算完成，目标 ≥4 天并记录书目。'),
       ('P3', '<b>睡眠记录：</b>每晚记一句入睡时间，目标 ≥5 天有记录、≥3 晚准点。')],
      '这一周最该表扬的不是 100 分，是<b>“错题从 6 题降到 0”这个过程</b>——它证明她能被方法改变，而不是只能被催。请把这句话具体讲给她听。拼音要分开治：z/c 用耳朵练，声调用“读—标—查”练，别混成一句“看仔细”。最后，阅读和睡眠这两项已经连续两周靠边站了，请把它们当流程而不是当奖励：到点就读、到点就关灯。',
      '数据来源：家长 12 月逐日反馈 · 12/7-12/13 作业照片 · 成长记录<br>本页为 第15周周报（12.07-12.13）')

