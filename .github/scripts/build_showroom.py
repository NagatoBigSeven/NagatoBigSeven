"""Offline artwork and bilingual README blocks from curated public sources."""
import re
from pathlib import Path
from build_showcase import FACTS, text, svg as base_svg

ROOT = Path(__file__).resolve().parents[2]


def svg(name, w, h, title, body):
    """Theme only showroom artwork; never regenerate approved character art."""
    flourish = [f'<path d="M{w-48} 13 q-16 15 2 26 q-27 4-20-21" fill="#C39B65" opacity=".55"/>',
                f'<path d="M{w-24} {h-24} q-12-10-12 0 q0 8 12 0 q12-10 12 0 q0 8-12 0 m-3 2-4 7 m10-7 4 7" fill="none" stroke="#A83F55" stroke-width="1.5" opacity=".5"/>',
                f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="23" fill="none" stroke="#A4ABD6" opacity=".3"/>'] if h>100 else []
    base_svg(name,w,h,title,body+flourish)
    path = ROOT/'assets'/name
    skin = '<style>.bg{fill:#ECE9E0}.panel{fill:#FFFEFA}.ink{fill:#353247}.muted{fill:#575166}.pulse{animation:pulse 6s ease-in-out infinite}@media(prefers-color-scheme:dark){.bg{fill:#22212D}.panel{fill:#343145}.ink{fill:#FFFFFF}.muted{fill:#DED9EB}.line{stroke:#B9BEE5}}@media(prefers-reduced-motion:reduce){.pulse{animation:none}}</style>'
    content=path.read_text(encoding='utf-8').replace('</style>','</style>'+skin,1)
    path.write_text(content,encoding='utf-8')


def book_covers():
    for i, post in enumerate(FACTS['posts']):
        body = [
            '<rect x="22" y="25" width="264" height="180" rx="12" fill="#353247" opacity=".14"/>',
            '<rect x="28" y="27" width="254" height="168" rx="8" fill="#FFFEFA"/>',
            '<path d="M44 185 H279 M44 189 H279 M44 193 H279" stroke="#D8D0C2" stroke-width="1"/>',
            '<rect x="16" y="18" width="262" height="166" rx="10" class="panel"/>',
            '<path d="M30 28 V176" class="line" stroke-width="7"/>',
            '<path d="M38 28 V176" stroke="#C39B65" stroke-width="1" opacity=".55"/>',
            '<path d="M250 18 v44 l-12 -9 -12 9 V18" class="accent"/>',
            text(46, 55, f'VOL. 0{i+1} / CHEMISTRY', 14, 'muted'),
            text(46, 107, post['title'], 17, bold=True),
            text(46, 144, post['date'], 17, 'muted'),
            text(46, 172, 'READ THE ORIGINAL →', 12, 'muted')]
        svg(f'blog-cover-{i+1}.svg', 300, 220, post['title']+' · '+post['date'], body)


def navigation(lang):
    labels = [('RESEARCH', '科研'), ('NOTES', '笔记'), ('BLOG', '随笔'), ('AFTER HOURS', '科研之外'), ('NAGATO', '长门')]
    icons = ['✧', '≡', '▤', '◇', '❀']
    for i, (en, cn) in enumerate(labels):
        body = [f'<path d="M12 45 H168" class="line" stroke-width="2"/>',
                '<circle cx="167" cy="15" r="2" class="accent pulse"/>',
                text(12, 31, f'0{i+1}', 14, 'muted'),
                text(40, 31, icons[i], 19, 'muted'),
                text(65, 31, cn if lang == 'cn' else en, 14, bold=True)]
        svg(f'nav-{i+1}-{lang}.svg', 180, 54, cn if lang == 'cn' else en, body)


def research_focus(lang, mobile):
    """Show one concrete research question per project."""
    cn = lang == 'cn'
    title = '我的研究' if cn else 'Research questions'
    rows = [
        ('AdsMind', '哪些吸附构型能保持分子完整？',
         ['Which adsorption geometries', 'keep the molecule intact?'],
         '<circle r="7"/><circle cx="-16" cy="-10" r="4"/><circle cx="16" cy="-10" r="4"/><circle cy="18" r="4"/><path d="M-13 -8 -6 -4 M13 -8 6 -4 M0 7V14"/>'),
        ('ChemTriage', '实验记录能否支持这份合成方案？',
         ['Do local laboratory records', 'support a proposed synthesis?'],
         '<rect x="-13" y="-16" width="26" height="32" rx="4"/><path d="M-6 -7H6 M-6 0H1 M-6 8L-2 12 7 4"/>'),
        ('CatDT', '数字孪生能否预测催化剂的性能？',
         ['Can a digital twin predict how', 'a catalyst will perform?'],
         '<path d="M-16 -9 0 -18 16 -9V9L0 18 -16 9Z M-16 -9 0 0 16 -9 M0 0V18"/>'),
    ]
    width, stride = (420, 106) if mobile else (900, 70)
    height = 72 + stride * len(rows)
    body = [text(26, 40, title, 23, bold=True),
            f'<rect x="16" y="56" width="{width-32}" height="{height-72}" rx="15" class="panel"/>']
    for i, (name, question, words, icon) in enumerate(rows):
        y = 56 + stride * i + stride // 2
        if i:
            body.append(f'<path d="M39 {y-stride//2} H{width-39}" class="line" opacity=".55"/>')
        body += [f'<circle cx="55" cy="{y}" r="25" class="accent"/>',
                 f'<g transform="translate(55 {y})" stroke="#353247" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{icon}</g>']
        if mobile:
            body.append(text(96, y-8 if cn else y-17, name, 23, bold=True))
            lines = [question] if cn else words
            body.extend(text(96, y+(21 if cn else 10)+23*j, line, 17, 'muted') for j, line in enumerate(lines))
        else:
            body += [text(100, y+8, name, 23, bold=True),
                     text(286, y+7, question if cn else ' '.join(words), 19, 'muted')]
    svg(f'research-focus-{lang}{"-mobile" if mobile else ""}.svg', width, height, title, body)


def project_summary(project, cn):
    if project == 'adsmind':
        method = '提出候选构型、松弛与结构验证' if cn else 'Propose, relax and verify'
        detail = (['AA20 与 OCD-GMAE62 的有效搜索率', 'MLFF 松弛次数约为枚举法的 1/14'] if cn else
                  ['Valid searches on AA20 and OCD-GMAE62', '≈14× fewer MLFF relaxations vs. enumeration'])
        contribution = (['主导闭环架构开发', '构建基准，评估不同模型的搜索表现'] if cn else
                        ['Led the development of the feedback loop', 'Built benchmarks and tested four LLM backends'])
        return 'AdsMind', '2606.19152v2', method, '100% / 98.8%', detail, contribution
    if project == 'chemtriage':
        method = '对照实验记录，审查合成方案' if cn else 'Review plans against lab records'
        detail = (['在两种方法均返回结果的 96 个案例中', 'ChemTriage 与 GPT-5.6 Sol 的平衡准确率'] if cn else
                  ['Balanced accuracy on 96 shared cases', 'ChemTriage vs. GPT-5.6 Sol'])
        contribution = (['实现 ChemTriage 和 ChemConsensus', '运行评测、分析结果并制图'] if cn else
                        ['Built ChemTriage and ChemConsensus', 'Ran the evaluations and analyzed the results'])
        return 'ChemTriage', '2611.37553v1', method, '70.8% vs 59.4%', detail, contribution
    method = '多智能体协作的催化剂数字孪生' if cn else 'A multi-agent digital twin for catalysis'
    detail = (['能垒计算成功率', '在 600 个催化表面上评估'] if cn else
              ['Barrier calculation success', 'Evaluated on 600 catalyst surfaces'])
    contribution = (['实现编程智能体基线并开展消融实验', '分析化学领域指导如何影响智能体的计算选择'] if cn else
                    ['Built coding-agent baselines and ran ablations', 'Tested how chemistry guidance shapes tool use'])
    return 'CatDT', '2606.05050v2', method, '41% → 84%', detail, contribution


def project_card(project, lang, mobile):
    cn = lang == 'cn'
    w, h = (420, 530) if mobile else (900, 360)
    name, arxiv, method, metric, detail, contribution = project_summary(project, cn)
    body = [text(24, 46, name, 32, bold=True),
            text(24, 86, method, 18 if mobile else 20, bold=True)]
    x, y = (70, 134) if mobile else (590, 30)
    if project == 'adsmind':
        source = (ROOT/'assets/pt111-example.svg').read_text(encoding='utf-8')
        defs = re.search(r'<defs>.*?</defs>', source, re.S).group(0)
        circles = ''.join(re.findall(r'<circle [^>]+/>', source))
        body += [defs, f'<ellipse cx="{x+135}" cy="{y+75}" rx="130" ry="98" class="panel" opacity=".65"/>',
                 f'<g transform="translate({x-110} {y-31}) scale(.54)">{circles}</g>',
                 f'<circle cx="{x+246}" cy="{y+10}" r="4" class="accent pulse"/>',
                 text(x+135, y+167, 'Pt(111) · 仓库坐标投影' if cn else 'Pt(111) · repository coordinates', 14, 'muted', center=True)]
    elif project == 'chemtriage':
        body += [text(x+135, y+23, '34 篇论文' if cn else '34 papers', 18, bold=True, center=True),
                 f'<path d="M{x+135} {y+34}v57 M{x+39} {y+67}h192 M{x+39} {y+67}v24 M{x+231} {y+67}v24" class="line" stroke-width="2"/>']
        states = ['支持', '待核实', '矛盾'] if cn else ['Supported', 'Unresolved', 'Contradicted']
        for index, state in enumerate(states):
            cx = x + 39 + index*96
            body += [f'<rect x="{cx-46}" y="{y+91}" width="92" height="35" rx="11" class="panel"/>',
                     text(cx, y+114, state, 14, center=True)]
        body.append(text(x+135, y+155, '102 条匹配记录' if cn else '102 matched records', 15, 'muted', center=True))
    else:
        body += [f'<path d="M{x+135} {y+74} L{x+45} {y+26} M{x+135} {y+74} L{x+225} {y+26} M{x+135} {y+74} L{x+45} {y+122} M{x+135} {y+74} L{x+225} {y+122}" class="line" stroke-width="3"/>']
        labels = ['中枢', '表面', '路径', '记忆', '动力学'] if cn else ['Hub', 'Surface', 'Pathway', 'Memory', 'Kinetics']
        for (nx, ny), label in zip([(135, 74), (45, 26), (225, 26), (45, 122), (225, 122)], labels):
            body += [f'<rect x="{x+nx-40}" y="{y+ny-16}" width="80" height="32" rx="12" class="panel"/>',
                     text(x+nx, y+ny+5, label, 14, 'muted', center=True)]
        body += [f'<circle cx="{x+135}" cy="{y+74}" r="23" class="line pulse" stroke-width="2"/>',
                 text(x+135, y+168, '智能体协作示意图' if cn else 'Agent coordination · schematic', 14, 'muted', center=True)]
    sy = 349 if mobile else 153
    body += [f'<rect x="20" y="{sy-35}" width="{w-40 if mobile else 540}" height="109" rx="14" class="panel"/>',
             text(34, sy+3, metric, 34, bold=True)]
    body.extend(text(34, sy+32+j*23, line, 16, 'muted') for j, line in enumerate(detail))
    cy = 465 if mobile else 271
    body += [text(24, cy, contribution[0], 16, bold=True),
             text(24, cy+23, contribution[1], 16, 'muted'),
             text(24, h-14, f'arXiv:{arxiv}', 14, 'muted')]
    svg(f'{project}-showcase-{lang}{"-mobile" if mobile else ""}.svg', w, h, name + ' · ' + method, body)


def bookshelf(lang, mobile):
    w, h = (420, 610) if mobile else (900, 290)
    body = [text(24, 40, 'CHEMISTRY ARCHIVE · 2021' if lang == 'en' else '化学随笔书架 · 2021', 24, bold=True)]
    for i, post in enumerate(FACTS['posts']):
        x, y, bw, bh = (24, 64+i*164, 372, 146) if mobile else (24+i*290, 66, 270, 160)
        body += [f'<rect x="{x+4}" y="{y+6}" width="{bw}" height="{bh}" rx="12" fill="#A4ABD6" opacity=".25"/>',
                 f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="12" class="panel"/>',
                 f'<path d="M{x+15} {y+8} V{y+bh-8}" class="line" stroke-width="5"/>',
                 f'<path d="M{x+bw-45} {y} v36 l-10 -8 -10 8 V{y}" fill="#A4ABD6"/>',
                 text(x+30, y+35, f'VOL. 0{i+1}', 16, 'muted'),
                 text(x+30, y+79, post['title'], 19, bold=True),
                 text(x+30, y+113, post['date'], 16, 'muted')]
    body += [text(24, h-22, 'Selected Chinese study posts · original cover artwork' if lang == 'en' else '中文学习随笔选读 · 封面为原创装饰图', 14, 'muted')]
    svg(f'blog-bookshelf-{lang}{"-mobile" if mobile else ""}.svg', w, h, 'Chemistry blog archive', body)


def structure():
    lines = (ROOT / 'assets/pt111-example.xyz').read_text(encoding='utf-8').splitlines()
    atoms = [line.split() for line in lines[2:] if line.strip()]
    assert len(atoms) == int(lines[0]) == 54 and all(a[0] == 'Pt' for a in atoms)
    points = []
    for atom in atoms:
        x, y, z = map(float, atom[1:4])
        points.append((.8*x-.4*y, .25*x+.3*y-.8*z))
    xmin, xmax = min(x for x,y in points), max(x for x,y in points)
    ymin, ymax = min(y for x,y in points), max(y for x,y in points)
    scale = min(600/(xmax-xmin), 220/(ymax-ymin))
    body = [text(24, 40, 'Pt(111) · 54 Pt · repository coordinates', 23, bold=True),
            '<defs><radialGradient id="pt" cx="30%" cy="25%"><stop stop-color="#fff"/><stop offset=".45" stop-color="#A4ABD6"/><stop offset="1" stop-color="#514C63"/></radialGradient></defs>']
    for x,y in sorted(points, key=lambda p:p[1]):
        cx, cy = 450+(x-(xmin+xmax)/2)*scale, 185+(y-(ymin+ymax)/2)*scale
        body.append(f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="13" fill="url(#pt)" stroke="#514C63" stroke-width="1"/>')
    body += [text(24, 346, 'Coordinate projection · not a new optimization result', 17, 'muted')]
    svg('pt111-example.svg', 900, 370, 'Projection of 54 Pt atoms from the AdsMind repository', body)


def research(lang):
    cn = lang == 'cn'
    heading = '成果入口 · 论文、代码与公开样例' if cn else 'Research entry points · papers, code & public examples'
    columns = '| 项目 | 论文 | 代码 | 数据 / 样例 | 我的工作 |' if cn else '| Project | Paper | Code | Data / examples | My work |'
    rows = [columns, '|:--|:--|:--|:--|:--|']
    for p in FACTS['projects']:
        code = f"[GitHub]({p['code']})"
        examples = f"[{'公开目录' if cn else 'Public directory'}]({p['examples']})" if p['examples'] else '—'
        if p.get('anchor'):
            work = f"[{'项目介绍' if cn else 'Project overview'}](#{p['anchor']})"
        else:
            work = f"[{'已合并的 PR' if cn else 'Merged PR'}]({p['contribution']})"
        rows.append(f"| **{p['name']}** | [arXiv]({p['paper']}) | {code} | {examples} | {work} |")
    base = FACTS['catdt_example_base']
    caption = '公开仓库案例 · 点击展开' if cn else 'Public repository examples · click to open'
    explanation = ('AdsMind 公开输入样例中 54 个铂原子的坐标投影。' if cn else 'Projection of the 54 platinum atoms in the AdsMind input sample.')
    source_label = '来源' if cn else 'Source'
    catdt = ('CatDT 的 AdsorbDiff 模块样例。左图为初始结构，右图为采样后的结构。' if cn else 'CatDT’s AdsorbDiff example shows the initial structure on the left and the sampled structure on the right.')
    return '\n\n'.join([
        f'<a id="research-entry-points"></a>\n\n### 🗂️ {heading}', '\n'.join(rows),
        f'<details>\n<summary><b>🔬 {caption}</b></summary>',
        f'<a href="{FACTS["pt_source"]}"><img src="./assets/pt111-example.svg" width="100%" alt="54 Pt atoms · repository coordinate projection" /></a>',
        f'{explanation} [{source_label}]({FACTS["pt_source"]}) · [XYZ](./assets/pt111-example.xyz)',
        f'<a href="{FACTS["catdt_example_source"]}"><img src="{base}initial_structure.png" width="46%" alt="AdsorbDiff Cu111_CO · initial structure" /> <img src="{base}diffused_structure.png" width="46%" alt="AdsorbDiff Cu111_CO · diffused structure" /></a>',
        f'{catdt} [{source_label}]({FACTS["catdt_example_source"]})', '</details>',
        f"[💬 {'公开科研交流' if cn else 'Ask a public research question'}](https://github.com/NagatoBigSeven/NagatoBigSeven/issues/new?template=research-question.yml) · [✉️ {'私密合作联系' if cn else 'Private collaboration'}](mailto:zzmhkust@gmail.com)"
    ])


def blog(lang):
    cn = lang == 'cn'
    return '\n\n'.join([
        '<a id="blog-bookshelf"></a>',
        '### 📖 化学随笔书架' if cn else '### 📖 Chemistry blog bookshelf',
        '<p align="center">'+ '\n'.join(f'<a href="{p["url"]}" title="{p["title"]}"><img src="./assets/blog-cover-{i+1}.svg" width="260" alt="{p["title"]} · {p["date"]}" /></a>' for i,p in enumerate(FACTS['posts']))+'</p>',
        '\n'.join(f"- [{p['title']}]({p['url']}) · {p['date']}" for p in FACTS['posts']),
        ('我在 2021 年写的几篇化学学习笔记。' if cn else 'Chemistry notes I wrote in Chinese in 2021.'),
        f"[{'浏览博客归档' if cn else 'Browse the blog archive'}]({FACTS['blog']})"
    ])


def update(path, marker, block, anchor):
    content = path.read_text(encoding='utf-8')
    wrapped = f'<!-- {marker}:START -->\n{block}\n<!-- {marker}:END -->'
    pattern = rf'<!-- {marker}:START -->.*?<!-- {marker}:END -->'
    if re.search(pattern, content, flags=re.S):
        content = re.sub(pattern, lambda _: wrapped, content, flags=re.S)
    else:
        assert content.count(anchor) == 1
        content = content.replace(anchor, anchor+'\n\n'+wrapped) if marker == 'SHOWROOM' else content.replace(anchor, wrapped+'\n\n'+anchor)
    path.write_text(content, encoding='utf-8')


if __name__ == '__main__':
    structure()
    book_covers()
    for lang, name in [('en', 'README.md'), ('cn', 'README_CN.md')]:
        navigation(lang)
        for mobile in (False, True):
            bookshelf(lang, mobile)
            research_focus(lang, mobile)
            for project in FACTS['projects']:
                if project.get('anchor'):
                    project_card(project['anchor'], lang, mobile)
        update(ROOT/name, 'SHOWROOM', research(lang), '<!-- PAPERS:END -->')
        update(ROOT/name, 'BLOG-BOOKSHELF', blog(lang), '<a id="geek-after-hours"></a>')
        path = ROOT/name
        content = path.read_text(encoding='utf-8')
        destinations = [
            ('featured-work', 'Research', '科研'),
            ('study-notes', 'Notes', '笔记'),
            ('blog-bookshelf', 'Blog', '随笔'),
            ('geek-after-hours', 'After hours', '科研之外'),
            ('character-cabinet', 'Nagato', '长门'),
        ]
        nav_links = [
            f'<a href="#{anchor}"><img src="./assets/nav-{i}-{lang}.svg" width="160" '
            f'alt="0{i} · {cn if lang == "cn" else en}" /></a>'
            for i, (anchor, en, cn) in enumerate(destinations, 1)
        ]
        nav = '<p align="center">' + '\n'.join(nav_links) + '</p>'
        marker = r'<!-- VISUAL-NAV:START -->.*?<!-- VISUAL-NAV:END -->'
        block = '<!-- VISUAL-NAV:START -->\n'+nav+'\n<!-- VISUAL-NAV:END -->'
        if re.search(marker,content,re.S):
            content = re.sub(marker,lambda _:block,content,flags=re.S)
        else:
            anchor = '<p align="center"><a href="#research-milestones">'
            start = content.index(anchor)
            end = content.index('</p>', start)+len('</p>')
            content = content[:end]+'\n\n'+block+content[end:]
        heading = '### 🌸 角色柜' if lang=='cn' else '### 🌸 Character cabinet'
        if heading not in content:
            content = content.replace('<a id="character-cabinet"></a>',heading+'\n\n<a id="character-cabinet"></a>')
        path.write_text(content,encoding='utf-8')
