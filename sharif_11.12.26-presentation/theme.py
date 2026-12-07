"""Shared vector components. Positions are in a 14.22 × 8 camera frame."""
from html import escape
import io
import keyword
import tokenize
from textwrap import dedent
from manim import *
import manimpango
import qrcode
BG, PANEL, BORDER = "#090B10", "#151B26", "#263447"
TEAL, PINK, VIOLET, GOLD = "#5BC0BE", "#C23E73", "#7162A3", "#B49A5B"
INK, MUTED = "#E2E8F0", "#8491A5"
CLASS = (TEAL,PINK)

def select_font(names, generic):
    installed = {f.casefold():f for f in manimpango.list_fonts()}
    return next((installed[f.casefold()] for f in names if f.casefold() in installed),generic)
SANS=select_font(["Inter","Segoe UI","Arial","DejaVu Sans","Liberation Sans"],"sans-serif")
MONO=select_font(["JetBrains Mono","Cascadia Mono","Consolas","DejaVu Sans Mono","Liberation Mono"],"monospace")

def pt(x,y): return np.array([x,y,0.])

def txt(s,size=26,color=INK,x=0,y=0,width=None,mono=False):
    m=Text(str(s),font=MONO if mono else SANS,font_size=size,color=color,disable_ligatures=True)
    if width and m.width>width: m.scale_to_fit_width(width)
    return m.move_to(pt(x,y))

def box(w,h,x=0,y=0,color=BORDER,fill=PANEL):
    return RoundedRectangle(width=w,height=h,corner_radius=.15,stroke_color=color,stroke_width=1.6,fill_color=fill,fill_opacity=1).move_to(pt(x,y))

def title(chapter,heading):
    return VGroup(txt(chapter.upper(),17,TEAL,-6.55,3.47,mono=True).align_to(pt(-6.55,0),LEFT),
        txt(heading,40,INK,-6.55,2.77,width=13).align_to(pt(-6.55,0),LEFT),
        Line(pt(-6.55,2.27),pt(6.55,2.27),color=BORDER,stroke_width=2))
    
def caption(s): return txt(s,24,INK,0,-3.38,width=13)

def arrow(a,b,color=MUTED):
    return Arrow(a,b,buff=.045,color=color,stroke_width=2.6,max_tip_length_to_length_ratio=.17,tip_length=.14)

def numbered_axes(xr,yr,w,h,cx,cy):
    ax=Axes(x_range=xr,y_range=yr,x_length=w,y_length=h,tips=False,axis_config={"color":MUTED,"stroke_width":1.5,"tick_size":.05}).move_to(pt(cx,cy))
    labels=VGroup()
    for v in np.arange(xr[0],xr[1]+.0001,xr[2]):
        labels.add(txt(f"{v:g}",18,MUTED).next_to(ax.c2p(v,yr[0]),DOWN,buff=.12))
    for v in np.arange(yr[0]+yr[2],yr[1]+.0001,yr[2]):
        labels.add(txt(f"{v:g}",18,MUTED).next_to(ax.c2p(xr[0],v),LEFT,buff=.12))
    return ax,labels

def github_qr(
    url="https://github.com/ni8vik",
    size=1.05,
    x=5.65,
    y=-3.15,
):
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=1,
        border=4,
    )

    qr.add_data(url)
    qr.make(fit=True)

    matrix = qr.get_matrix()
    n = len(matrix)
    cell_size = size / n

    background = Square(
        side_length=size + 0.10,
        stroke_color=TEAL,
        stroke_width=1.2,
        fill_color=INK,
        fill_opacity=1,
    ).move_to(pt(x, y))

    modules = VGroup()

    left = x - size / 2
    top = y + size / 2

    for row, values in enumerate(matrix):
        for col, enabled in enumerate(values):
            if enabled:
                module = Square(
                    side_length=cell_size + 0.002,
                    stroke_width=0,
                    fill_color=BG,
                    fill_opacity=1,
                ).move_to(
                    pt(
                        left + (col + 0.5) * cell_size,
                        top - (row + 0.5) * cell_size,
                    )
                )
                modules.add(module)

    return VGroup(background, modules)

class CodePanel(VGroup):
    """Measure rows as monospace text with token colors and explicit leading columns."""
    def __init__(self,filename,source,w=6.4,h=3.3,x=0,y=0,size=22):
        super().__init__()
        self.back=box(w,h)
        head=txt(filename,17,TEAL,mono=True,width=w-.5)
        head.move_to(pt(-w/2+.24,h/2-.28),aligned_edge=LEFT)
        self.rows=VGroup()
        for line in dedent(source).strip("\n").expandtabs(4).splitlines():
            raw=line.lstrip()
            column=len(line)-len(raw)
            try:
                tokens=list(tokenize.generate_tokens(io.StringIO(raw).readline))
            except (tokenize.TokenError,IndentationError):
                tokens=[]
            pos=0
            markup=""
            for tok in tokens:
                if tok.start[0]!=1 or not tok.string or tok.type in (tokenize.NEWLINE,tokenize.ENDMARKER): continue
                color=TEAL if keyword.iskeyword(tok.string) else GOLD if tok.type in (tokenize.NUMBER,tokenize.STRING) else INK
                markup+=escape(raw[pos:tok.start[1]])+f'<span foreground="{color}">{escape(tok.string)}</span>'
                pos=tok.end[1]
            markup+=escape(raw[pos:])
            m=MarkupText(markup or "·",font=MONO,font_size=size,color=INK,disable_ligatures=True)
            if not raw: m.set_opacity(0)
            pitch=size/48*.5
            m.move_to(pt(column*pitch*.6,-len(self.rows)*size/48*.90),aligned_edge=LEFT)
            self.rows.add(m)
        self.rows.scale(min(1,(w-.5)/max(self.rows.width,.01),(h-.88)/max(self.rows.height,.01)))
        self.rows.move_to(pt(-w/2+.25,h/2-.66),aligned_edge=UL)
        self.add(self.back,head,self.rows)
        self.move_to(pt(x,y))
    def highlight(self,*indices):
        rows=VGroup(*(self.rows[i] for i in indices))
        return RoundedRectangle(width=self.back.width-.19,height=rows.height+.14,corner_radius=.05,
            stroke_width=1,stroke_color=GOLD,fill_color=GOLD,fill_opacity=.12).move_to([self.back.get_x(),rows.get_y(),0])
def signal(edge,reverse=False,color=TEAL):
    start,end=edge.get_start(),edge.get_end()
    if reverse:start,end=end,start
    return ShowPassingFlash(Line(start,end,stroke_color=color,stroke_width=7),time_width=.55)
