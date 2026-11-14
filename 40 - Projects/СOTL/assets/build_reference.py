from pathlib import Path
import json, html, textwrap, subprocess

ROOT = Path(__file__).resolve().parent.parent

# Each row: label, prerequisites, tier, priority, explanation.
D = [
('Temple',[],1,'S','Основа Sermon и Doctrines.'),
('Sleeping Bags',['Temple'],1,'S','Место для сна каждого принятого Follower.'),
('Farm Plot',['Temple'],1,'S','Начать выращивать еду до исчерпания стартовых запасов.'),
('Farming Bundle',['Farm Plot'],1,'S','Открывает Farmer Station и Seed Silo одновременно.'),
('Cult II',[],2,'S','Порог: 4 предыдущих открытия. Больше мест Worship и вместимость Shrine.'),
('Lumberyard',['Cult II','Farm Plot'],2,'S','Восстанавливает возобновляемое производство Lumber.'),
('Stone Mine',['Cult II','Farm Plot'],2,'A','Открыть, но строить после Lumberyard и резерва Coins.'),
('Shelter',['Cult II','Sleeping Bags'],2,'A','Предшественник санитарных зданий. Улучшать жильё постепенно.'),
('Body Pit',['Sleeping Bags'],1,'A','Предшественников Cult II не требует. Резерв для первой смерти.'),
('Offering Statue',['Cult II','Sleeping Bags'],2,'A','Ресурсы и путь к Tabernacle. Строительство пока необязательно.'),
('Refinery',[],3,'S','Порог: 10 открытий. Сначала одна постройка и целевые материалы.'),
('Janitor Station',['Refinery','Shelter'],3,'S','Снимает регулярную уборку с Lamb. Цена требует Gold Bars.'),
('Outhouse',['Refinery','Shelter'],3,'A','Концентрирует обычный Fertilizer. Базовый Janitor Station не опустошает его.'),
('Fertiliser Silo',['Refinery','Farming Bundle'],3,'A','Автоматическое внесение доступного Fertilizer.'),
('Tabernacle',['Offering Statue'],2,'B','Предшественник Cheaper Rituals. Не требует постройки самого Tabernacle.'),
('Cheaper Rituals',['Refinery','Tabernacle'],3,'S','Снижает материальную цену Rituals на 50%. Особенно полезно при регулярном Ritual Fast.'),
('Scarecrow',['Cult II','Farming Bundle'],2,'A','Поднять раньше при потере семян от птиц. Дорог для первого дефицита Lumber.'),
('Harvest Totem',['Refinery','Scarecrow'],3,'A','Ускорение роста полезно только при работающих посеве, поливе и сборе.'),
('Prison',['Cult II','Sleeping Bags'],2,'A','Страховка от Dissenters и путь к Confession Booth.'),
('Confession Booth',['Refinery','Prison'],3,'A','Ускоряет развитие выбранного ценного Follower.'),
('Cult III',[],4,'S','Порог: 20 открытий. Нужен для Farmer Station II.'),
('Farmer Station II',['Cult III','Farming Bundle'],4,'S','Главная автоматизация ранней экономики: Followers начинают собирать урожай.'),
('Healing Bay',['Refinery','Shelter'],3,'A','При болезни или перед Resurrection поднять раньше #12–20, сохраняя зависимости.'),
('Grand Shelter',['Cult III','Healing Bay'],4,'A','Не разрушается. Улучшать существующие Shelters, а не сносить жильё.'),
('Ritual Cool Downs',['Cult III','Cheaper Rituals'],4,'A','Вдвое короче ожидание Rituals. Само по себе не даёт Bones.'),
('Cult IV',[],5,'S','Порог: 25 открытий. Открывает улучшенные добывающие здания.'),
('Lumberyard II',['Cult IV','Lumberyard'],5,'S','Больше запас и выше скорость. Нужны материалы из Anchordeep.'),
('Stone Mine II',['Cult IV','Stone Mine'],5,'A','Улучшать при расходе Stone, а не ради симметрии с Lumberyard II.'),
('Outhouse II',['Cult IV','Outhouse'],5,'A','Большая вместимость уменьшает частоту обслуживания.'),
('Missionary',['Cult II','Farm Plot'],2,'B','До устойчивого штата не отвлекать рабочего и не рисковать ценным Follower.'),
('Demonic Summoning Circle',['Missionary'],2,'A','Один Demon. Поднять раньше при повторных смертях на Crusade.'),
('Demonic Summoning Circle II',['Refinery','Demonic Summoning Circle'],3,'A','Два разных типа Demons, но два отсутствующих работника.'),
('Demonic Summoning Circle III',['Cult IV','Demonic Summoning Circle II'],5,'B','Третий Demon после стабилизации работников и еды.'),
('Missionary II',['Refinery','Missionary'],3,'B','Два одновременных отправления. Использовать не обязательно оба.'),
('Missionary III',['Cult IV','Missionary II'],5,'C','Три отправления только при избытке работников.'),
('Refinery II',['Cult III','Farm Plot'],4,'A','Улучшение очереди. Для постройки требуется существующая Refinery.'),
('Propaganda Speakers',['Refinery','Prison'],3,'B','Ускорение в радиусе, но платное топливо. Не сжигать дефицитные Gold Bars.'),
('Shrine Flame Bundle',['Refinery','Tabernacle'],3,'B','Ускорение Worship за топливо. Ранние Grass и Lumber нужны еде и стройке.'),
('Shrine Flame II',['Cult III','Shrine Flame Bundle'],4,'C','Выгодно при постоянной загрузке Worship и свободном топливе.'),
('Shrine Flame III',['Cult IV','Shrine Flame II'],5,'C','Позднее ускорение. Не отдельный уровень Cult.'),
('Trap Scarecrow',['Cult III','Scarecrow'],4,'B','Птицы становятся дополнительным Meat. Дорогие refined materials.'),
('Healing Bay II',['Cult IV','Grand Shelter'],5,'B','Экономия на повторном лечении. Требуется Healing Bay для строительства.'),
('Tabernacle II',['Cult III','Shrine Flame Bundle'],4,'C','Вместимость полезна, если Tabernacle действительно используется.'),
('Tabernacle III',['Cult IV','Tabernacle II'],5,'C','Для большого штата Worship и более редкого сбора.'),
('Compost',['Cult III','Fertiliser Silo'],4,'C','Открывает Compost Bin. Конкурирует с Grassy Gruel за Grass.'),
('Basic Decorations',['Shelter'],2,'D','В этой последовательности не нужны для счётчика. Взять раньше допустимо как дешёвое открытие.'),
('Bone Decorations',['Cult III','Demonic Summoning Circle II'],4,'D','Декор после функциональных приоритетов.'),
]

S = [
('Hearts of the Faithful',[],1,'S','Постоянные дополнительные полсердца. Работает в каждом Crusade.'),
('Curse of the Horde',['Hearts of the Faithful'],1,'S','Открывает Hounds of Fate, Maelstrom, Point of Corruption. Сильный новый безопасный вариант, но выпадение случайно.'),
('Might of the Devout I',[],2,'S','После 2 открытий. Повышает начальный уровень Weapons. Стабильный эффект в каждом новом Crusade.'),
('Curse of the Occultist',['Might of the Devout I','Curse of the Horde'],2,'S','Divine Guardian, Cleansing Fire, Path of the Righteous. Ранний приоритет защиты и урона.'),
('Bane Weapons',['Hearts of the Faithful'],1,'B','Нужны как предшественник Vampiric Weapons. Poison срабатывает случайно, не гарантирует спасение.'),
('Hearts of the Faithful II',[],3,'S','После 5 открытий. Ещё полсердца в каждом Crusade.'),
('Weapon Mastery',['Hearts of the Faithful II'],3,'S','Открывает Heavy Attacks, включая дистанционный бросок Axe. Требуется тренировка расхода Fervour.'),
('Fervour of the Righteous I',['Might of the Devout I'],2,'A','Дополнительный запас на один Curse. Полезен при заполнении шкалы, не является регенерацией.'),
('Might of the Devout II',[],4,'S','После 8 открытий. Следующая постоянная ступень стартового уровня Weapons.'),
('Vampiric Weapons',['Might of the Devout I','Bane Weapons'],2,'A','Шанс лечения после убийства. Хорошо на обычных врагах, слабее в одиночном Boss без прислужников.'),
('Curse of the Tundra',['Hearts of the Faithful II','Curse of the Occultist'],3,'A','Divine Blizzard, Death’s Squall, Touch of Ithaqua. Контроль обычных противников.'),
('Necromantic Weapons',['Hearts of the Faithful II','Vampiric Weapons'],3,'B','Призраки после убийств. Работают на группах, меньше пользы на одиночном Boss.'),
('Might of the Devout III',[],5,'S','После 12 открытий. Приоритет выше поздних случайных эффектов.'),
('Zealous Weapons',['Might of the Devout II','Necromantic Weapons'],4,'B','Получение Devotion через собранный Fervour. Экономическая польза и путь к Merciless Weapons.'),
('Curse of the Necromancer',['Might of the Devout II','Curse of the Tundra'],4,'B','Death’s Attendant, Touch of the Revenant, Divine Blight. Чаще раскрываются на группах.'),
('Fervour of the Righteous II',['Might of the Devout II','Fervour of the Righteous I'],4,'A','Ещё один дополнительный Curse в запасе. Стабильная возможность сохранить заряд для Boss.'),
('Might of the Devout IV',[],6,'S','После 16 открытий. Сильный гарантированный прирост стартового уровня.'),
('Might of the Devout V',['Might of the Devout IV'],6,'S','Ещё выше стартовый уровень Weapons. Не требует Godly Weapons.'),
('Might of the Devout VI',['Might of the Devout V'],6,'S','Последняя подтверждённая бесплатная ступень. Точный диапазон уровней здесь не экстраполируется.'),
('Axe Mastery',['Might of the Devout IV','Weapon Mastery'],6,'S','Усиление Heavy Attack любимого Axe. Воздействует при использовании этого приёма, не на все атаки.'),
('Merciless Weapons',['Might of the Devout III','Zealous Weapons'],5,'A','Шанс Critical Hit. Непосредственная боевая польза на обычных врагах и Bosses.'),
('Godly Weapons',['Might of the Devout IV','Merciless Weapons'],6,'A','Повышенный урон редких Weapons. Не повышает каждое выпавшее оружие автоматически.'),
('Kudaai’s Blessing',['Might of the Devout I','Bane Weapons'],2,'A','Перевыбор в стартовой комнате с потерей уровня. Поднять раньше при неудобном стартовом оружии.'),
('Eyes of the Lost Relics',['Might of the Devout IV'],6,'A','Расширяет пул Relics. Польза проявляется при встрече соответствующей Relic.'),
('Blessings of the Relics',['Might of the Devout IV','Eyes of the Lost Relics'],6,'A','Добавляет Blessed Relics. Сначала для защитных вариантов.'),
('Damnation of the Relics',['Might of the Devout IV','Eyes of the Lost Relics'],6,'B','Добавляет Damned Relics. Не считать каждый эффект улучшением для текущей сборки.'),
('Curse of the Beguiler',['Might of the Devout III','Curse of the Necromancer'],5,'B','Strike of the Crown, Oath of the Crown, Call of the Crown. Possession сильнее против групп, чем одинокого Boss.'),
('Dagger Mastery',['Might of the Devout IV','Weapon Mastery'],6,'A','Усиление Heavy Attack Dagger. Поднять выше Axe Mastery, если переходишь на Dagger.'),
('Blunderbuss Mastery',['Might of the Devout IV','Weapon Mastery'],6,'A','Усиление Heavy Attack, дополнительный патрон и дистанция. Ценно при частом использовании Blunderbuss.'),
('Sword Mastery',['Might of the Devout IV','Weapon Mastery'],6,'B','Усиление Heavy Attack Sword. Позднее, если Sword не основной выбор.'),
('Hammer Mastery',['Might of the Devout IV','Weapon Mastery'],6,'B','Усиление Heavy Attack Hammer. Высокий потенциал при уверенном выборе окна.'),
('Gauntlet Master',['Might of the Devout IV','Weapon Mastery'],6,'B','Так написано в таблице Wiki. Сверить возможное Gauntlet Mastery в интерфейсе PS5. Усиливает Heavy Attack Gauntlets.'),
]

Q = [
('Work & Worship',1,'Faithful Trait','Industrious Trait'),
('Sustenance',1,'Ritual Fast','Feasting Ritual'),
('Sustenance',2,'Grass Eater Trait','Cannibal Trait'),
('Possessions',1,'Extort Tithes','Bribe Follower'),
('Work & Worship',2,'Inspire','Intimidate'),
('Afterlife',1,'Belief in Afterlife Trait','Belief in Sacrifice Trait'),
('Afterlife',2,'Ritual of Resurrection','Funeral'),
('Possessions',2,'Belief in Materialism Trait','Belief in False Idols Trait'),
('Possessions',3,'Alms for the Poor','Ritual of Enrichment'),
('Law & Order',1,'Ascend Follower Ritual','Murder Follower'),
('Law & Order',2,'Wedding','Ritualistic Fight Pit'),
('Law & Order',3,'Belief in Absolution Trait','Belief in Original Sin Trait'),
('Law & Order',4,'Loyalty Enforcer','Tax Enforcer'),
('Sustenance',3,'Ritual of the Ocean’s Bounty','Ritual of the Harvest'),
('Work & Worship',3,'Ritual of Enlightenment','The Glory of Construction'),
('Work & Worship',4,'Holy Day Ritual','Glory Through Toil'),
('Afterlife',3,'Respect Your Elders','Good Die Young'),
('Afterlife',4,'Return to the Earth','Grieve the Fallen'),
('Sustenance',4,'Belief in Prohibition Trait','Substances Encouraged'),
('Possessions',4,'Devotee Trait','Sacral Architecture Trait'),
('Sins',1,'Rite of Lust','Rite of Wrath'),
('Sins',2,'Sinner’s Pride','Gluttony of Cannibals'),
('Sins',3,'Doctrinal Extremist','Violent Extremist'),
('Sins',4,'Born of Sin','Blind Allegiance'),
]

def validate(rows, gates):
    seen=set()
    for i,(name,pre,*_) in enumerate(rows,1):
        assert set(pre)<=seen,(i,name,set(pre)-seen)
        assert len(seen)>=gates.get(name,0),(i,name,'count gate')
        assert name not in seen
        seen.add(name)

validate(D,{'Cult II':4,'Refinery':10,'Cult III':20,'Cult IV':25})
validate(S,{'Might of the Devout I':2,'Hearts of the Faithful II':5,'Might of the Devout II':8,'Might of the Devout III':12,'Might of the Devout IV':16})

def table(rows):
    out=['| № | Upgrade | Priority | Prerequisites | Why / When |','|---|---|---|---|---|']
    for i,(name,pre,tier,priority,reason) in enumerate(rows,1):
        req=', '.join(pre) or ('None' if i==1 else 'Счётчик открытий, см. пояснение')
        out.append(f'| {i} | {name} | {priority} | {req} · Tier {tier} | {reason} |')
    return '\n'.join(out)

def graph(rows,kind):
    # Logical tiers only. No claim that positions reproduce the game's UI.
    known={'Temple','Sleeping Bags','Farm Plot','Farming Bundle','Cult II','Lumberyard','Stone Mine'} if kind=='divine' else set()
    tiers=sorted(set(x[2] for x in rows)); positions={}; counts={}
    for tier in tiers:
        subset=[(i,r) for i,r in enumerate(rows,1) if r[2]==tier]
        counts[tier]=len(subset)
        for j,(i,r) in enumerate(subset): positions[r[0]]=(70+j*260,190+(tier-1)*285,i,r)
    w=max(counts.values())*260+100; h=max(tiers)*285+170
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
    '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#8295ac"/></marker></defs>',
    f'<rect width="{w}" height="{h}" fill="#101826"/>',
    f'<text x="50" y="46" fill="#fff" font-family="Arial" font-size="28">{("Divine Inspiration" if kind=="divine" else "Sermon Upgrades")} — Verified Dependency Map</text>',
    '<text x="50" y="82" fill="#ffca72" font-family="Arial" font-size="19">SCHEMATIC ONLY • NOT THE GAME UI • FREE CONTENT • 15 NOV 2026</text>',
    '<text x="50" y="111" fill="#bfcde0" font-family="Arial" font-size="17">Numbers = recommended order • Green = high priority • Blue border = confirmed or logically implied unlock</text>',
    '<text x="50" y="138" fill="#bfcde0" font-family="Arial" font-size="17">Arrows = listed prerequisites • Count gates shown on nodes • Divine map omits update nodes with unverified edges</text>']
    for name,(x,y,i,r) in positions.items():
        for pre in r[1]:
            px,py,*_=positions[pre]
            if py==y:
                svg.append(f'<path d="M {px+105},{py+75} Q {(px+x)/2+105},{py+125} {x+105},{y+75}" fill="none" stroke="#66788e" stroke-width="1.6" marker-end="url(#arrow)"/>')
            else:
                svg.append(f'<path d="M {px+105},{py+75} C {px+105},{py+145} {x+105},{y-65} {x+105},{y}" fill="none" stroke="#66788e" stroke-width="1.6" marker-end="url(#arrow)"/>')
    gates={'Cult II':4,'Refinery':10,'Cult III':20,'Cult IV':25} if kind=='divine' else {'Might of the Devout I':2,'Hearts of the Faithful II':5,'Might of the Devout II':8,'Might of the Devout III':12,'Might of the Devout IV':16}
    for name,(x,y,i,r) in positions.items():
        fill='#123c35' if r[3]=='S' else '#25334b'; stroke='#6bb9ff' if name in known else '#72839a'
        svg.append(f'<rect x="{x}" y="{y}" width="220" height="76" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="{4 if name in known else 1.5}"/>')
        lines=textwrap.wrap(f'{i}. {name}',22)
        for j,line in enumerate(lines): svg.append(f'<text x="{x+12}" y="{y+25+j*21}" fill="white" font-family="Arial" font-size="17">{html.escape(line)}</text>')
        if name in gates: svg.append(f'<text x="{x+6}" y="{y+100}" fill="#ffca72" font-family="Arial" font-size="16">Requires {gates[name]} prior unlocks</text>')
    svg.append('</svg>')
    path=ROOT/'assets'/f'{kind}-dependency-map.svg'; path.write_text('\n'.join(svg))
    subprocess.run(['rsvg-convert','-w','2600','-o',str(path.with_suffix('.png')),str(path)],check=True)

def doctrines_graph():
    cats=['Work & Worship','Sustenance','Possessions','Afterlife','Law & Order','Sins']
    w=1800; h=850
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">',f'<rect width="{w}" height="{h}" fill="#101826"/>',
    '<text x="40" y="45" fill="white" font-family="Arial" font-size="30">Doctrines — Global Choice Order</text>',
    '<text x="40" y="80" fill="#ffca72" font-family="Arial" font-size="18">SCHEMATIC • NOT THE GAME UI • #1 confirmed • Ascend Follower Ritual unconfirmed • Sins after third Bishop</text>',
    '<text x="40" y="112" fill="#bfcde0" font-family="Arial" font-size="18">Number = global choice • Row = tier within category • Green = immediate food / economy • Purple = conditional choice</text>']
    for col,cat in enumerate(cats):
        x=35+col*292
        svg.append(f'<text x="{x}" y="165" fill="white" font-family="Arial" font-size="21">{html.escape(cat)}</text>')
        for i,(c,t,best,alt) in enumerate(Q,1):
            if c!=cat: continue
            y=190+(t-1)*147; fill='#123c35' if i in [2,3,4] else '#25334b'
            if i in [9,16,19]: fill='#44315f'
            svg.append(f'<rect x="{x}" y="{y}" width="270" height="118" rx="12" fill="{fill}" stroke="{"#6bb9ff" if i==1 else "#73839a"}" stroke-width="{4 if i==1 else 1}"/>')
            lines=textwrap.wrap(f'{i}. {best}',27)
            for j,line in enumerate(lines): svg.append(f'<text x="{x+12}" y="{y+26+j*22}" fill="white" font-family="Arial" font-size="17">{html.escape(line)}</text>')
            svg.append(f'<text x="{x+12}" y="{y+101}" fill="#bfcde0" font-family="Arial" font-size="14">Tier {t} • alternative in reference</text>')
    svg.append('</svg>'); p=ROOT/'assets'/'doctrine-choice-map.svg';p.write_text('\n'.join(svg))
    subprocess.run(['rsvg-convert','-o',str(p.with_suffix('.png')),str(p)],check=True)

def farm():
    w=750; h=780; svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">',f'<rect width="{w}" height="{h}" fill="#101826"/>',
    '<text x="35" y="44" font-family="Arial" font-size="27" fill="white">Farm Module — 24 → 32 Farm Plots</text>',
    '<text x="35" y="79" font-family="Arial" font-size="17" fill="#bfcde0">Central Farmer Station 2×2 • Two surrounding tile layers</text>']
    for y in range(6):
        for x in range(6):
            station=x in [2,3] and y in [2,3]; expand=(x,y) in [(0,0),(1,0),(4,0),(5,0),(0,5),(1,5),(4,5),(5,5)]
            color='#4c86ab' if station else '#3c3b29' if expand else '#1b6952'
            svg.append(f'<rect x="{80+x*86}" y="{120+y*86}" width="80" height="80" rx="7" fill="{color}"/>')
            label='FS' if station else '+' if expand else 'P'
            svg.append(f'<text x="{112+x*86}" y="{168+y*86}" fill="white" font-family="Arial" font-size="24">{label}</text>')
    for i,line in enumerate(['P = initial 24 Farm Plots • + = add only if needed','Seed Silo: outside the plot square, near the farmer','Fertiliser Silo / Scarecrow / Harvest Totem: outside first','Check the highlighted range before confirming placement','Layout is a planning schematic; crop output is not guaranteed']):
        svg.append(f'<text x="35" y="{675+i*22}" fill="#bfcde0" font-family="Arial" font-size="16">{html.escape(line)}</text>')
    svg.append('</svg>');p=ROOT/'assets'/'farm-module.svg';p.write_text('\n'.join(svg));subprocess.run(['rsvg-convert','-o',str(p.with_suffix('.png')),str(p)],check=True)

if __name__=='__main__':
    (ROOT/'assets'/'strategy-data.json').write_text(json.dumps({'divine':D,'sermon':S,'doctrines':Q},ensure_ascii=False,indent=2))
    for k,rows in [('divine',D),('sermon',S)]:
        graph(rows,k)
    doctrines_graph();farm()
    print(f'Validated: {len(D)} Divine nodes, {len(S)} Sermon nodes, {len(Q)} Doctrine choices')
