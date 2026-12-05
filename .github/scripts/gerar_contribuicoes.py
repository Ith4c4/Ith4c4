"""Gera um SVG animado do grafico de contribuicoes: uma linha de varredura (estilo monitor cardiaco) passa pelas colunas e faz cada dia com atividade brilhar.
Uso: GITHUB_TOKEN=... GITHUB_USER=Ith4c4 python gerar_contribuicoes.py saida.svg   (DEMO=1 usa dados de exemplo)"""
import os, sys, re, json, random, urllib.request

def buscar_html(user):
    """Le o mesmo grafico publico do perfil (inclui contribuicoes privadas quando a opcao esta ativa no perfil)."""
    req = urllib.request.Request(f'https://github.com/users/{user}/contributions', headers={'User-Agent': 'Mozilla/5.0'})
    h = urllib.request.urlopen(req).read().decode('utf8')
    semanas = {}
    for m in re.finditer(r'for="contribution-day-component-(\d+)-(\d+)"[^>]*>\s*(No|\d+) contributions? on', h):
        d, w, n = int(m.group(1)), int(m.group(2)), m.group(3)
        semanas.setdefault(w, []).append((d, 0 if n == 'No' else int(n)))
    total = int(re.search(r'([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year', h).group(1).replace(',', ''))
    return total, [sorted(semanas[w]) for w in sorted(semanas)]

def buscar_dias(user):
    """Lista (data ISO, contagem) do grafico publico do perfil, ordenada."""
    req = urllib.request.Request(f'https://github.com/users/{user}/contributions', headers={'User-Agent': 'Mozilla/5.0'})
    h = urllib.request.urlopen(req).read().decode('utf8')
    cont = {m.group(1): 0 if m.group(2) == 'No' else int(m.group(2))
            for m in re.finditer(r'for="(contribution-day-component-\d+-\d+)"[^>]*>\s*(No|\d+) contributions? on', h)}
    dias = []
    for td in re.findall(r'<td[^>]*data-date="[^"]*"[^>]*>', h):
        d, i = re.search(r'data-date="([^"]+)"', td).group(1), re.search(r'id="([^"]+)"', td).group(1)
        dias.append((d, cont.get(i, 0)))
    return sorted(dias)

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

def mural(total, weeks):
    """Cartao de estatisticas (mesma contagem do grafico) com rank por contribuicoes em 12 meses."""
    dias = [c for w in weeks for _, c in w]
    ativos = sum(1 for c in dias if c); melhor = max(dias + [0]); seq = atual = 0
    for c in dias:
        atual = atual + 1 if c else 0; seq = max(seq, atual)
    rank = next(r for lim, r in [(1500, 'S'), (800, 'A+'), (400, 'A'), (200, 'B+'), (100, 'B'), (50, 'C+'), (0, 'C')] if total >= lim)
    linhas = [('Contribuicoes (12 meses)', total), ('Dias com atividade', ativos), ('Maior sequencia (dias)', seq), ('Melhor dia', melhor)]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="420" height="170" viewBox="0 0 420 170" font-family="Courier New, Courier, monospace">',
         '<rect width="420" height="170" rx="6" fill="#0b0b0d"/>',
         '<text x="20" y="32" font-size="16" fill="#a51a1a" letter-spacing="3">ESTATISTICAS</text>',
         '<circle cx="342" cy="96" r="40" fill="none" stroke="#a51a1a" stroke-width="3"/>',
         f'<text x="342" y="108" font-size="34" font-weight="bold" fill="#3fae5a" text-anchor="middle">{rank}</text>',
         '<text x="342" y="32" font-size="12" fill="#8b949e" text-anchor="middle" letter-spacing="3">RANK</text>']
    for i, (k, v) in enumerate(linhas):
        y = 62 + i * 28
        o.append(f'<text x="20" y="{y}" font-size="14" fill="#c9c2b0">{k}</text><text x="262" y="{y}" font-size="16" fill="#3fae5a" text-anchor="end" font-weight="bold">{v}</text>')
    o.append('</svg>'); return '\n'.join(o)

MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']

def streak_atividade(dias):
    """dias: lista (data ISO, contagem), ordenada. Sequencia pela regra do GitHub: dia sem contribuicao zera."""
    n = [c for _, c in dias]
    rec = cur = 0
    for c in n:
        cur = cur + 1 if c else 0; rec = max(rec, cur)
    atual = 0
    for c in reversed(n[:-1] if n and n[-1] == 0 else n):  # hoje sem contribuicao ainda nao zera
        if not c: break
        atual += 1
    por_mes = {}
    for d, c in dias: por_mes[d[:7]] = por_mes.get(d[:7], 0) + c
    meses = sorted(m for m in por_mes if m >= min((d[:7] for d, c in dias if c), default='0000'))[-12:]
    ativos = sum(1 for c in n if c)
    mx = max([por_mes[m] for m in meses] + [1])
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="420" height="170" viewBox="0 0 420 170" font-family="Courier New, Courier, monospace">',
         '<rect width="420" height="170" rx="6" fill="#0b0b0d"/>',
         '<text x="20" y="28" font-size="16" fill="#a51a1a" letter-spacing="3">SEQUENCIA</text>']
    for x, rot, v in [(20, 'ATUAL', atual), (150, 'RECORDE', rec), (280, 'DIAS ATIVOS', ativos)]:
        o.append(f'<text x="{x}" y="50" font-size="11" fill="#8b949e" letter-spacing="1">{rot}</text>'
                 f'<text x="{x}" y="72" font-size="20" font-weight="bold" fill="#3fae5a">{v}</text>')
    melhor = max(meses, key=lambda m: por_mes[m])
    for i, m in enumerate(meses):
        v = por_mes[m]; h = max(2, round(v / mx * 44)); x = 20 + i * 32
        cor = '#3fae5a' if m == melhor else ('#2f6e43' if v else '#161b22')
        o.append(f'<rect x="{x}" y="{136-h}" width="22" height="{h}" rx="2" fill="{cor}"/>')
        if m == melhor: o.append(f'<text x="{x+11}" y="{130-h}" font-size="10" fill="#c9c2b0" text-anchor="middle">{v}</text>')
        o.append(f'<text x="{x+11}" y="153" font-size="10" fill="#8b949e" text-anchor="middle">{MESES[int(m[5:])-1]}</text>')
    o.append('</svg>'); return '\n'.join(o)

def dados():
    if os.environ.get('DEMO'): return demo()
    user = os.environ['GITHUB_USER']
    try:
        total, weeks = buscar_html(user)
        if len(weeks) >= 50: return total, weeks
    except Exception as e:
        print('leitura do grafico publico falhou, usando a API:', e)
    return buscar(user, os.environ['GITHUB_TOKEN'])

if __name__ == '__main__':
    out = sys.argv[1]
    total, weeks = dados()
    open(out, 'w', encoding='utf8').write(svg(total, weeks))
    open(os.path.join(os.path.dirname(out), 'mural.svg'), 'w', encoding='utf8').write(mural(total, weeks))
    if not os.environ.get('DEMO'):
        try:
            dias = buscar_dias(os.environ['GITHUB_USER'])
            if len(dias) >= 350: open(os.path.join(os.path.dirname(out), 'streak.svg'), 'w', encoding='utf8').write(streak_atividade(dias))
        except Exception as e:
            print('cartao de sequencia nao gerado:', e)
