"""Every flag: its name, how sure we are of it, cloth, pole and emblem. Sources and doubts of each: docs/flags.md.

mark: 'known' a flag or its colour and sign are described or painted at the time; 'coins' the sign is from coins, seals, inscriptions or poems
and the cloth is ours; 'ours' our own design. age: 0 prologue, 1 to 4 the ages of the game, 5 the 18th century. art: (figure, middle across as
a part of the width, middle down 0-100, size, turned to the pole, colours).
"""


def FLAGS_OF(g):
    class X: pass
    f = X(); f.__dict__.update(g); L, F = True, {}
    def add(key, name, age, mark, shape, cloth, art=None, **kw):
        F[key] = dict(name=name, age=age, mark=mark, shape=shape, cloth=cloth, art=art if isinstance(art, list) else [art] if art else [], **kw)
    N, G, W, K = f.NAVY, f.GOLD, f.WHITE, f.INKY

    # ---------------------------------------------------------------- Gram Age
    add('bharata', 'Bharatas', 0, 'ours', 'streamer', f.OCHRE, (f.horse, .19, 50, .6, L, dict(c='#5a2a16', m=K)), ink=None, border=3, head='spear', tassels=f.MAROON)
    add('magadha', 'Magadha', 1, 'coins', 'swallow', f.MAROON, (f.sixarm, .34, 50, .74, 0, dict(c=G, b=f.OCHRE)), hem=f.OCHRE, head='pot', tassels=G)
    add('kosala', 'Kosala', 1, 'ours', 'round', '#d8a02a', (f.bull, .4, 50, .66, L, dict(c=W)), hem=f.DGREEN, head='leaf')
    add('vajji', 'Vajji', 1, 'ours', 'tails3', f.TEAL, (f.goose, .29, 50, .62, L, dict(c=W)), hem=f.CREAM, head='ball')
    add('vatsa', 'Vatsa', 1, 'ours', 'pennon', f.DGREEN, (f.elephant, .22, 50, .52, L, dict(c=f.CREAM, cloth=None, trunk='down')), hem=G, head='pot')
    add('avanti', 'Avanti', 1, 'ours', 'swallow', f.BLACK, (f.chariot, .33, 50, .6, L, dict(c=G, d=f.RED)), hem=f.RED, head='spear')
    add('gandhara', 'Gandhara', 1, 'ours', 'slant', '#8d2f3a', (f.horse, .44, 50, .58, L, dict(c=f.CREAM)), line=G, hem=f.CREAM, head='ball')
    add('paurava', 'Pauravas', 1, 'ours', 'pennon', f.SAFFRON, (f.elephant, .22, 50, .54, L, dict(c=W, cloth=f.BLUE)), hem=f.MAROON, head='spear', tassels=f.MAROON)
    add('macedon', 'Macedon', 1, 'coins', 'square', f.CRIMSON, (f.star, .5, 50, .84, 0), hem=G, fringe=G, head='spear', pole='#8a6a40')

    # ---------------------------------------------------------------- Nagar Age
    add('maurya', 'Mauryas', 2, 'coins', 'square', f.NAVY, (f.peacock, .5, 52, .72, 0, dict(body='#2f86c8', fan='#3c9a4a')), hem=G, line=None, fringe=G, head='pot', w=112)
    add('kalinga', 'Kalinga', 2, 'ours', 'swallow', f.TEAL, (f.elephant, .33, 50, .64, L, dict(c=W, cloth=f.RED)), hem=f.CREAM, head='leaf', tassels=f.RED)
    add('seleucid', 'Seleucids', 2, 'coins', 'square', '#4b2f86', (f.anchor, .5, 50, .76, 0), cloth2=None, hem=G, fringe=G, head='spear', pole='#8a6a40')
    add('greeks', 'Indo-Greeks', 2, 'coins', 'square', f.SKY, (f.elephant, .5, 48, .66, L, dict(c=W, cloth=None, trunk='down')), hem=W, head='spear', pole='#8a6a40')
    add('satavahana', 'Satavahanas', 2, 'coins', 'rect', f.BLUE, (f.ship, .5, 50, .72, 0), hem=G, head='pot')
    add('kshatrapa', 'Western Satraps', 2, 'coins', 'round', '#b4552a', (f.hills, .4, 50, .72, 0, dict(c=f.CREAM)), hem=f.CREAM, head='ball')
    add('kushan', 'Kushans', 2, 'coins', 'square', f.CRIMSON, (f.tamgha_kushan, .5, 50, .78, 0), hem=N, line=G, head='tug')
    add('gupta', 'Guptas', 2, 'coins', 'swallow', f.YELLOW, (f.axe, .32, 50, .7, 0, dict(c=N, h=f.CRIMSON)), hem=f.CRIMSON, ink=None, head='pot', tassels=f.CRIMSON)
    add('naga', 'Naga kings', 2, 'ours', 'tails3', [f.DGREEN, f.CREAM, f.DGREEN], None, hem=f.OCHRE, head='leaf', tassels=f.OCHRE) # three kings of the plain; no sign, because we know none that all three shared
    add('vakataka', 'Vakatakas', 2, 'ours', 'slant', '#a34a1c', (f.tree, .42, 50, .68, 0, dict(c='#4d9a3a', trunk=f.CREAM)), hem=f.CREAM, head='leaf')
    add('huna', 'Hunas', 2, 'coins', 'tails3', f.BLACK, (f.tamgha_alchon, .3, 50, .72, 0, dict(c=W)), hem=f.CRIMSON, head='tug', pole='#3a2a20')
    add('malava', 'Yashodharman', 2, 'coins', 'swallow', f.CRIMSON, (f.pillar, .32, 50, .68, 0, dict(c=f.CREAM)), hem=G, head='ball')
    add('chera', 'Cheras', 2, 'coins', 'swallow', f.DGREEN, (f.bow, .34, 50, .68, 0, dict(c=G, a=W)), hem=G, head='leaf', tassels=G)
    add('pandya', 'Pandyas', 2, 'coins', 'triangle', f.RED, (f.fishes, .27, 50, .44, 0, dict(c=G)), hem=G, head='pot', tassels=G)

    # ---------------------------------------------------------------- Kila Age
    add('harsha', 'Harsha', 3, 'coins', 'square', f.CRIMSON, (f.bull, .5, 50, .72, L, dict(c=W)), hem=G, fringe=G, head='pot')
    add('chalukya', 'Chalukyas', 3, 'coins', 'swallow', f.SAFFRON, (f.boar, .34, 48, .64, L, dict(c=W)), hem=f.MAROON, head='pot', tassels=f.MAROON)
    add('pallava', 'Pallavas', 3, 'coins', 'rect', '#b01f2a', (f.lion, .5, 50, .66, L, dict(c=G, m='#f2d98a')), hem=W, head='leaf')
    add('rashtrakuta', 'Rashtrakutas', 3, 'known', 'pennon', f.GREEN, None, hem=G, head='sun', deco=rivers(f), tassels=G)
    add('pala', 'Palas', 3, 'ours', 'long', '#d9a441', (f.elephant, .2, 50, .5, L, dict(c='#5a5560', cloth=f.RED)), hem=f.MAROON, head='ball')
    add('pratihara', 'Pratiharas', 3, 'coins', 'triangle', N, (f.boar, .27, 50, .46, L, dict(c=G, d=K)), hem=G, head='spear')
    add('paramara', 'Paramaras', 3, 'ours', 'swallow', f.TEAL, (f.sword, .32, 50, .7, 0), hem=f.YELLOW, head='leaf')
    add('chandela', 'Chandelas', 3, 'coins', 'square', f.OCHRE, (f.rampant, .5, 52, .72, L, dict(c=f.MAROON, m='#4a0e0c')), hem=f.MAROON, ink=None, head='pot')
    add('chaulukya', 'Chaulukyas', 3, 'ours', 'tails3', '#f0e4c8', (f.elephant, .29, 50, .6, L, dict(c=f.CRIMSON, cloth=G)), hem=f.CRIMSON, head='pot')
    add('chauhan', 'Chauhans', 3, 'coins', 'swallow', f.SAFFRON, (f.lancer, .35, 46, .55, L, dict(c=W, rider=f.CRIMSON)), hem=f.CRIMSON, head='spear', tassels=f.CRIMSON)
    add('chola', 'Cholas', 3, 'coins', 'swallow', f.CRIMSON, (f.tiger, .36, 50, .66, L, dict(c=f.YELLOW)), hem=G, head='pot', tassels=G)
    add('wganga', 'Western Gangas', 3, 'coins', 'triangle', f.CRIMSON, (f.elephant, .26, 50, .44, L, dict(c=G, cloth=None, trunk='down')), hem=W, head='leaf')
    add('ganga', 'Eastern Gangas', 3, 'coins', 'triangle', f.YELLOW, (f.bull, .27, 50, .44, L, dict(c=f.CRIMSON, d=K)), hem=f.CRIMSON, ink=None, head='pot', tassels=f.CRIMSON)
    add('teluguchoda', 'Telugu Chodas', 3, 'ours', 'tails3', '#1f3f73', (f.sun, .30, 50, .60, 0, dict(c=G, rays=12)), hem=G, head='ball', tassels=G)
    add('gajapati', 'Gajapatis', 4, 'ours', 'rect', '#8e1f16', (f.elephant, .5, 50, .64, L, dict(c=W, cloth=f.YELLOW, trunk='up')), hem=G, fringe=G, head='pot', tassels=G)
    add('hoysala', 'Hoysalas', 3, 'coins', 'rect', f.DGREEN, [(f.rampant, .65, 50, .68, L, dict(c=G)), (f.sword, .2, 58, .44, 0)], hem=G, head='pot')
    add('kakatiya', 'Kakatiyas', 3, 'coins', 'rect', '#a8441c', (f.boar, .5, 48, .68, L, dict(c=f.CREAM)), hem=f.DGREEN, line=f.CREAM, head='leaf')
    add('yadava', 'Yadavas', 3, 'ours', 'swallow', f.BLUE, (f.hillfort, .33, 50, .64, 0), hem=f.YELLOW, head='pot')
    add('kashmir', 'Kashmir', 3, 'ours', 'slant', '#e8e0cc', (f.crocus, .44, 50, .66, 0, dict(petal='#7f74d0')), hem='#5a4fa8', head='spear')
    add('sindh', 'Sindh', 3, 'ours', 'pennon', '#1f7f86', (f.palm, .2, 50, .54, 0, dict(c=f.YELLOW, t=f.CREAM)), hem=f.CREAM, head='ball')
    add('gahadavala', 'Gahadavalas', 3, 'coins', 'triangle', '#7a1f2a', (arrow(f), .24, 50, .5, 0), hem=f.YELLOW, head='pot')
    add('kamarupa', 'Kamarupa', 3, 'coins', 'long', f.CRIMSON, (f.elephant, .2, 50, .5, L, dict(c=W, cloth=None)), hem=f.YELLOW, head='leaf')
    add('umayyad', 'Umayyads', 3, 'known', 'rect', '#efe8d6', None, hem='#d8cba8', head='spear', fringe='#cbb98a')
    add('ghaznavid', 'Ghaznavids', 3, 'known', 'swallow', f.BLACK, (f.lion, .36, 50, .64, L, dict(c=G, m=f.OCHRE)), hem='#4a4642', head='spear')
    add('ghurid', 'Ghurids', 3, 'known', 'swallow', [f.CRIMSON, f.BLACK], None, border=4, line=None, head='tug', tassels=f.BLACK)
    add('srivijaya', 'Srivijaya', 3, 'ours', 'tails3', f.YELLOW, (f.ship, .3, 50, .62, 0, dict(hull=f.CRIMSON, sail=W, masts=1)), hem=f.CRIMSON, head='leaf')

    # ---------------------------------------------------------------- Shahi Age
    add('mamluk', 'Delhi: Mamluks', 4, 'known', 'swallow', [f.BLACK, f.RED], (f.lion, .32, 50, .5, L, dict(c=G)), head='tug', border=4)
    add('khalji', 'Delhi: Khaljis', 4, 'ours', 'rect', f.BLACK, (f.swords, .5, 48, .66, 0), hem=f.GREEN, head='spear')
    add('tughlaq', 'Delhi: Tughlaqs', 4, 'known', 'rect', f.GREY, None, deco=vband(f), hem=f.BLACK, fringe=f.SILVER, border=4, head='ball')
    add('lodi', 'Delhi: Sayyids and Lodis', 4, 'ours', 'triangle', f.DGREEN, (f.sword, .24, 50, .5, 0), hem=W, head='spear')
    add('sur', 'Surs', 4, 'ours', 'swallow', '#2a4f86', (f.lion, .34, 50, .56, L, dict(c=W, m=f.CREAM)), hem=f.YELLOW, head='ball')
    add('mongol', 'Mongols (Chagatai)', 4, 'coins', 'tails3', W, (f.tamgha_chagatai, .3, 50, .7, 0), hem=f.BLUE, head='tug', pole='#3a2a20')
    add('timurid', 'Timurids', 4, 'known', 'swallow', '#e9e2d0', (f.rings3, .32, 50, .74, 0, dict(c=f.CRIMSON)), hem=f.TEAL, head='tug')
    add('vijayanagara', 'Vijayanagara', 4, 'coins', 'rect', f.CRIMSON, [(f.boar, .36, 56, .58, L, dict(c=G)), (f.sword, .8, 52, .66, 0), (f.sun, .13, 20, .24, 0, dict(rays=10))], hem=G, head='pot', w=150)
    add('bahmani', 'Bahmanis', 4, 'ours', 'flame', f.BLACK, (f.crownmark, .23, 50, .46, 0), hem=G, head='leaf')
    add('ahmadnagar', 'Ahmadnagar', 4, 'known', 'swallow', f.GREEN, None, hem=G, line=G, head='leaf', tassels=G)
    add('bijapur', 'Bijapur', 4, 'known', 'swallow', f.YELLOW, None, hem=f.GREEN, line=f.GREEN, head='ball', tassels=f.GREEN)
    add('golconda', 'Golconda', 4, 'known', 'rect', f.TEAL, None, line=G, fringe=G, hem=G, head='ball')
    add('gujarat', 'Gujarat Sultanate', 4, 'ours', 'pennon', f.CRIMSON, (f.ship, .22, 50, .5, 0, dict(hull=f.CREAM)), hem=W, head='ball')
    add('malwa', 'Malwa Sultanate', 4, 'ours', 'triangle', f.RED, (f.lion, .28, 50, .42, L, dict(c=W, m=f.CREAM)), hem=f.BLACK, head='spear')
    add('mewar', 'Mewar', 4, 'known', 'triangle', f.CRIMSON, (f.sun, .26, 50, .52, 0, dict(rays=16, core='#f4c850')), hem=G, fringe=W, head='sun', tassels=G)
    add('marwar', 'Marwar', 4, 'known', 'rect', [f.SAFFRON, W, f.RED, f.YELLOW, f.GREEN], None, border=3, head='spear', fringe=G)
    add('amber', 'Amber', 4, 'known', 'triangle', [f.RED, f.YELLOW, W, f.GREEN, N], None, border=3, head='pot')
    add('bundela', 'Bundelas', 4, 'ours', 'swallow', f.SAFFRON, (f.swords, .33, 48, .6, 0), hem=N, head='spear')
    add('mughal', 'Mughals', 4, 'known', 'flame', f.DGREEN, (f.lionsun, .23, 57, .43, L), hem=G, head='leaf', tassels=G)
    add('ahom', 'Ahoms', 4, 'coins', 'rect', f.BLACK, (f.dragonlion, .47, 52, .62, L), hem=f.YELLOW, fringe=f.RED, head='leaf')
    add('gondwana', 'Gondwana', 4, 'coins', 'rect', f.YELLOW, lion_over_elephant(f), hem=f.GREEN, head='leaf')
    add('maratha', 'Marathas', 4, 'known', 'swallow', '#ee6a10', None, border=4, head='spear', tassels='#ee6a10', wind=1.15)
    add('calicut', 'Calicut', 4, 'ours', 'long', W, (f.palm, .2, 50, .52, 0), hem=f.CRIMSON, head='ball')
    add('portugal', 'Portuguese', 4, 'known', 'rect', W, (f.sphere, .5, 48, .74, 0, dict(c='#d2372a', band=G)), hem=f.CRIMSON, head='ball', pole='#8a6a40')

    # ---------------------------------------------------------------- the 18th century
    add('peshwa', 'Maratha Confederacy', 5, 'known', 'swallow', '#ee6a10', None, hem=G, fringe=G, deco=brocade(f), head='pot', cords=f.CRIMSON)
    add('shinde', 'Shindes of Gwalior', 5, 'ours', 'triangle', '#e4571a', (f.sun, .25, 50, .48, 0, dict(rays=14)), hem=f.CRIMSON, head='spear')
    add('holkar', 'Holkars of Indore', 5, 'known', 'swallow', [f.RED, W, f.RED, W], None, border=3, head='spear', tassels=f.RED)
    add('sikh', 'Sikh misls', 5, 'coins', 'triangle', f.YELLOW, (f.leafmark, .24, 50, .5, 0, dict(c=N, d=f.SKY)), hem=N, ink=None, head='spear', tassels=N)
    add('bharatpur', 'Bharatpur', 5, 'ours', 'rect', f.YELLOW, (f.fort, .5, 52, .74, 0), hem=f.CRIMSON, head='spear')
    add('bengal', 'Bengal', 5, 'ours', 'swallow', W, (f.sword, .34, 50, .7, 0, dict(c='#7f8a92')), hem=f.GREEN, line=f.GREEN, head='leaf')
    add('awadh', 'Awadh', 5, 'coins', 'triangle', f.GREEN, (f.fishes, .27, 50, .44, 0, dict(c=f.SILVER)), hem=G, head='leaf', tassels=G)
    add('hyderabad', 'Hyderabad', 5, 'known', 'rect', f.YELLOW, (f.disc, .5, 50, .7, 0, dict(c=W)), hem=f.DGREEN, head='ball')
    add('carnatic', 'Arcot', 5, 'ours', 'flame', f.GREEN, (f.rampant, .22, 52, .48, L, dict(c=W, m=f.CREAM)), hem=W, head='ball')
    add('mysore', 'Mysore', 5, 'coins', 'swallow', f.CRIMSON, (f.sun, .33, 50, .7, 0, dict(rays=16, core=f.YELLOW)), hem=G, deco=babri(f), head='leaf', tassels=G)
    add('travancore', 'Travancore', 5, 'ours', 'rect', f.RED, (f.elephant, .5, 50, .66, L, dict(c=W, cloth=G, trim=f.CREAM)), hem=W, head='pot')
    add('sivaganga', 'Sivaganga', 5, 'ours', 'pennon', f.DGREEN, (f.swords, .22, 48, .5, 0), hem=f.RED, head='spear')
    add('persia', 'Persia', 5, 'known', 'triangle', f.YELLOW, (f.lionsun, .26, 58, .42, L, dict(sunc=f.RED)), hem=f.RED, head='spear')
    add('durrani', 'Durranis', 5, 'ours', 'triangle', f.BLACK, (f.sword, .24, 50, .5, 0), hem=f.CRIMSON, line=W, head='tug')
    add('dutch', 'Dutch Company', 5, 'known', 'rect', f.RED, (f.arrows7, .46, 54, .66, L), hem=None, border=3, head='ball', pole='#8a6a40')
    add('french', 'French', 5, 'known', 'rect', W, (f.lilies, .5, 50, .66, 0), hem=None, border=3, head='ball', pole='#8a6a40')
    add('company', 'English Company', 5, 'known', 'wide', [f.RED, W] * 6 + [f.RED], (f.rampant, .2, 34, .38, L, dict(c=f.NAVY, m=f.BLUE)), border=2, deco=canton(f), head='ball', pole='#8a6a40')
    return F


# -------------------------------------------------------------------- patterns woven or painted over the whole cloth
def rivers(f):
    """Two rivers, side by side: white Ganga, dark Yamuna."""
    def go(s, A, C, H, w):
        import numpy as np
        for y0, c in ((38, f.WHITE), (62, '#1d4f9a')):
            for o in (-7, 0, 7):
                b = np.abs(s.y - (50 + (y0 - 50) * (1 - .35 * s.x / w)) - o * (1 - .3 * s.x / w) - 4.4 * np.sin(s.x / 7.5)) < 2.5; M = A & b & (s.x > 8) & (s.x < w * .74); C[M] = f.lin(c); H += .8 * M
    return go
def vband(f):
    def go(s, A, C, H, w): M = A & (abs(s.x - w * .4) < 12); C[M] = f.lin(f.BLACK); H += .6 * M
    return go
def babri(f):
    """The leaf-shaped tiger stripes of Tipu's cloths, round the sun."""
    def go(s, A, C, H, w):
        import numpy as np
        for i in range(int(w / 15) + 1):
            for j in range(6):
                x, y = 6 + i * 15 + (j % 2) * 7.5, 13 + j * 15.4
                if np.hypot(x - w * .33, y - 50) < 41: continue
                M = A & ((((s.x - x) + .35 * (s.y - y)) / 2.9) ** 2 + ((s.y - y) / 6.4) ** 2 < 1); C[M] = f.lin(f.YELLOW); H += .7 * M
    return go
def brocade(f):
    """Gold sprigs woven into the cloth."""
    def go(s, A, C, H, w):
        for i in range(9):
            for j in range(5):
                x, y = 15 + i * 17, 16 + j * 17 + (i % 2) * 8.5; M = A & (abs(s.x - x) / 3.6 + abs(s.y - y) / 4.6 < 1); C[M] = f.lin(f.GOLD); H += .8 * M
    return go
def canton(f):
    def go(s, A, C, H, w): M = A & (s.x < w * .4) & (s.y < 60); C[M] = f.lin(f.WHITE); H += .5 * M
    return go
def arrow(f):
    def fn(s, c=None):
        s.limb([(50, 0), (50, 92)], 8, 5, 2, f.GOLD, 0, 0); s.part([(50, 116), (68, 82), (50, 90), (32, 82)], 6, 6, 4, f.WHITE, 0)
        for i in range(3): s.limb([(50, 8 + i * 11), (34, -4 + i * 11)], 7, 4, 3, f.WHITE, 0, 0); s.limb([(50, 8 + i * 11), (66, -4 + i * 11)], 7, 4, 3, f.WHITE, 0, 0)
    return fn
def lion_over_elephant(f):
    return [(lambda s: f.elephant(s, '#4d4a52', None, trunk='down'), .52, 68, .5, True), (lambda s: f.lion(s, f.RED, f.MAROON), .48, 32, .46, True)]
