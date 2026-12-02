"""Gera um SVG animado do grafico de contribuicoes: uma linha de varredura (estilo monitor cardiaco) passa pelas colunas e faz cada dia com atividade brilhar.
Uso: GITHUB_TOKEN=... GITHUB_USER=Ith4c4 python gerar_contribuicoes.py saida.svg   (DEMO=1 usa dados de exemplo)"""
import os, sys, json, random, urllib.request

def buscar(user, token):
    q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday}}}}}}'
    req = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query': q, 'variables': {'u': user}}).encode(),
                                 headers={'Authorization': f'bearer {token}', 'Content-Type': 'application/json'})
    cal = json.load(urllib.request.urlopen(req))['data']['user']['contributionsCollection']['contributionCalendar']
    return cal['totalContributions'], [[(d['weekday'], d['contributionCount']) for d in w['contributionDays']] for w in cal['weeks']]

def demo():
    random.seed(7); weeks = []; total = 0
    for w in range(53):
        days = []
        for d in range(7):
            c = random.choice([0, 0, 0, 0, 1, 2, 4, 7]) if random.random() < .45 else 0
            if 36 < w < 46: c = random.choice([0, 1, 3, 5, 8, 12])
            days.append((d, c)); total += c
        weeks.append(days)
    return total, weeks

def svg(total, weeks):
    cell, gap, x0, y0 = 11, 3, 14, 44
    step = cell + gap; n = len(weeks); W = x0 * 2 + n * step; H = y0 + 7 * step + 22
    mx = max([c for w in weeks for _, c in w] + [1])
    greens = ['#1f4a2e', '#2f6e43', '#3f9a58', '#5fd47e']
    empty = '#161b22'; T = 9.0; fim = 0.92
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Courier New, Courier, monospace">']
    o.append(f'<text x="{x0}" y="22" font-size="14" fill="#a51a1a" letter-spacing="4">ATIVIDADE</text>')
    o.append(f'<text x="{W-x0}" y="22" font-size="13" fill="#8b949e" text-anchor="end">{total} contribuicoes nos ultimos 12 meses</text>')
    for i, w in enumerate(weeks):
        t = (i + 0.5) / n * fim
        for d, c in w:
            x = x0 + i * step; y = y0 + d * step
            if c == 0:
                o.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{empty}"/>'); continue
            col = greens[min(3, int(c / mx * 4 - 0.001))]
            o.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{col}"><animate attributeName="fill" calcMode="discrete" dur="{T}s" repeatCount="indefinite" '
                     f'values="{col};{col};#d9ffe4;{col};{col}" keyTimes="0;{max(t-0.01,0):.4f};{t:.4f};{t+0.03:.4f};1"/></rect>')
    run = (n - 1) * step
    o.append(f'<g><animateTransform attributeName="transform" type="translate" dur="{T}s" repeatCount="indefinite" values="0 0;{run} 0;{run} 0" keyTimes="0;{fim};1"/>')
    o.append(f'<rect x="{x0+cell/2-1}" y="{y0-6}" width="2" height="{7*step+2}" fill="#3fae5a" opacity=".85"/>')
    o.append(f'<rect x="{x0+cell/2-13}" y="{y0-6}" width="12" height="{7*step+2}" fill="#3fae5a" opacity=".15"/></g>')
    o.append('</svg>'); return '\n'.join(o)

if __name__ == '__main__':
    out = sys.argv[1]
    total, weeks = demo() if os.environ.get('DEMO') else buscar(os.environ['GITHUB_USER'], os.environ['GITHUB_TOKEN'])
    open(out, 'w', encoding='utf8').write(svg(total, weeks))
