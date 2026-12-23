"""Poisson su punteggi finali noti prima della data di analisi."""
import csv
from collections import Counter, defaultdict
from datetime import date
from io import StringIO
from math import isfinite
from penaltyblog.models import PoissonGoalsModel


def estimate(text, home, away, cutoff):
    home,away=home.strip(),away.strip()
    if not home or not away or home.casefold()==away.casefold():
        raise ValueError('Indica due squadre distinte, con i nomi usati nel CSV.')
    try:
        until=date.fromisoformat(cutoff)
    except ValueError:
        raise ValueError('Indica la data della prossima partita.') from None
    text=text.lstrip('\ufeff')
    reader=csv.DictReader(StringIO(text),delimiter=';' if ';' in text.partition('\n')[0] else ',')
    if not set(['data','casa','ospite','gol_casa','gol_ospite']).issubset(reader.fieldnames or []):
        raise ValueError('Intestazione richiesta: data;casa;ospite;gol_casa;gol_ospite')
    records={}
    ignored=duplicates=0
    for idx,r in enumerate(reader,2):
        try:
            when=date.fromisoformat(r['data'].strip())
            if when>=until:
                ignored+=1
                continue
            a,b=r['casa'].strip(),r['ospite'].strip()
            x,y=int(r['gol_casa']),int(r['gol_ospite'])
            if not a or not b or a.casefold()==b.casefold() or min(x,y)<0:
                raise ValueError
        except (ValueError,TypeError,AttributeError):
            raise ValueError(f'Riga {idx} non valida. Usa date AAAA-MM-GG e gol interi.') from None
        key=(when,a,b)
        if key in records:
            if records[key]!=(x,y):
                raise ValueError(f'Risultati in conflitto alla riga {idx}.')
            duplicates+=1
        records[key]=(x,y)
    counts=Counter()
    graph=defaultdict(set)
    for _,a,b in records:
        counts.update([a,b])
        graph[a].add(b)
        graph[b].add(a)
    if not (counts[home] and counts[away]):
        raise ValueError('Controlla i nomi delle squadre e la data. Mancano risultati precedenti.')
    if len(records)<20 or min(counts[home],counts[away])<4 or len(counts)<3:
        raise ValueError('Campione ridotto. GE richiede almeno 20 gare, 3 squadre e 4 gare per ciascuna squadra selezionata.')
    seen=set()
    todo=[home]
    while todo:
        t=todo.pop()
        if t not in seen:
            seen.add(t)
            todo.extend(graph[t]-seen)
    if len(seen)!=len(counts):
        raise ValueError('Usa un unico campionato con squadre collegate da incontri comuni.')
    if len(counts)>128:
        raise ValueError('Seleziona un singolo campionato.')
    _,a,b=zip(*records)
    x,y=zip(*records.values())
    try:
        model=PoissonGoalsModel(list(x),list(y),list(a),list(b))
        model.fit()
        grid=model.predict(home,away,max_goals=20)
        values=list(map(float,[grid.home_win,grid.draw,grid.away_win,
                              grid.home_goal_expectation,grid.away_goal_expectation]))
        if not all(isfinite(x) and x>=0 for x in values) or abs(sum(values[:3])-1)>1e-6:
            raise ValueError
    except Exception as exc:
        raise ValueError('Stima non stabile. Controlla risultati e copertura del campionato.') from exc
    return dict(n=len(records),home=home,away=away,h=counts[home],a=counts[away],
                ignored=ignored,duplicates=duplicates,values=values,cutoff=cutoff)
