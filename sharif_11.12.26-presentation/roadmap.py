from theme import *
def tree_icon():
    points=[pt(0,.71),pt(-.85,.04),pt(.85,.04),pt(-1.32,-.69),pt(-.39,-.69),pt(.46,-.69),pt(1.33,-.69)]
    edges=VGroup(*[Line(points[i],points[j],color=MUTED,stroke_width=3) for i,j in [(0,1),(0,2),(1,3),(1,4),(2,5),(2,6)]])
    nodes=VGroup(*[Dot(p,radius=.14,color=(VIOLET if i<3 else [TEAL,PINK,PINK,TEAL][i-3])) for i,p in enumerate(points)])
    return VGroup(edges,nodes)
def engine_icon():
    p=[pt(-1.55,.55),pt(-1.55,-.35),pt(-.53,.1),pt(.55,.1),pt(1.55,.1)]
    nodes=VGroup()
    for i,(pos,name) in enumerate(zip(p,["a","b","×","+","d"])):
        shape=Circle(radius=.24,color=VIOLET,fill_color=PANEL,fill_opacity=1) if i in (2,3) else box(.57,.48,color=TEAL)
        nodes.add(VGroup(shape,txt(name,21)).move_to(pos))
    edges=VGroup(*[arrow(nodes[i].get_right(),nodes[j].get_left(),TEAL) for i,j in [(0,2),(1,2),(2,3),(3,4)]])
    c=VGroup(box(.51,.39,color=TEAL),txt("c",18)).move_to(pt(.55,.89))
    edges.add(arrow(c.get_bottom(),nodes[3].get_top(),TEAL),arrow(pt(1.54,-.54),pt(-.55,-.54),GOLD))
    nodes.add(c)
    return VGroup(edges,nodes)
class Roadmap:
    def __init__(self):
        self.heading=txt("From Decision to Gradient",48,INK,0,3.06)
        self.sub=txt("Machine Learning from Scratch",24,MUTED,0,2.38)
        self.cards=[];self.arts=[];self.subs=[];self.marks=[]
        for i,(name,subtitle,art,color) in enumerate([
            ("Decision Tree","Learning through decisions",tree_icon(),TEAL),
            ("Nanograd","Learning through gradients",engine_icon(),VIOLET)]):
            x=(-1 if i==0 else 1)*3.46
            bg=box(6.14,3.90,x,-.36)
            art.scale(1.25).move_to(pt(x,.25))
            sub=txt(subtitle,22,MUTED,x,-1.89)
            card=VGroup(bg,art,txt(name,36,INK,x,-1.22),sub)
            self.cards.append(card);self.arts.append(art);self.subs.append(sub)
            self.marks.append(txt("✓",23,TEAL,x+2.67,1.26))
        self.bridge=Line(pt(-.39,-.35),pt(.39,-.35),color=MUTED,stroke_width=2)
        self.all=VGroup(self.heading,self.sub,self.bridge,*self.cards)
    def open(self,s):
        s.play(FadeIn(self.heading),FadeIn(self.sub),run_time=.6)
        for card in self.cards:
            bg,art,name,sub=card
            s.play(FadeIn(VGroup(bg,name,sub)),run_time=.48)
            s.play(Create(art[0]),FadeIn(art[1],shift=.08*UP),run_time=.65)
        s.play(Create(self.bridge),run_time=.35)
        s.add(self.all);s.pause()
    def enter(self,s,i):
        frame=s.camera.frame
        card=self.cards[i]
        self.anchor=card[0].get_center().copy()
        self.world_width=frame.width
        self.factor=self.world_width/5.94
        s.play(card[0].animate.set_stroke(TEAL if i==0 else VIOLET,width=3),run_time=.32)
        s.play(frame.animate.move_to(self.anchor).set(width=5.94),run_time=1.35)
        # Coordinate change for chapter builders. Camera and roadmap receive
        # the same similarity, so no rendered point moves on the screen.
        self.all.shift(-self.anchor).scale(self.factor,about_point=ORIGIN)
        frame.move_to(ORIGIN).set(width=self.world_width)
        self.all.set_z_index(-30)
        self.cover=Rectangle(width=frame.width+.1,height=frame.height+.1,stroke_width=0,fill_color=BG,fill_opacity=1).set_z_index(-10)
        seed=self.arts[i].copy().set_z_index(0) if i==0 else None
        if seed is not None:s.add(seed)
        s.play(FadeIn(self.cover),run_time=.32)
        s.kept=[self.all,self.cover]
        return seed
    
    def leave(self,s,i):
        s.play(FadeOut(self.cover),run_time=.3)
        frame=s.camera.frame
        self.all.scale(1/self.factor,about_point=ORIGIN).shift(self.anchor)
        frame.set(width=5.94).move_to(self.anchor)
        s.play(frame.animate.set(width=self.world_width).move_to(ORIGIN),run_time=1.45)
        mark=self.marks[i]
        s.play(FadeIn(mark),self.cards[i][0].animate.set_stroke(TEAL,width=2),run_time=.35)
        self.all.add(mark)
        s.add(self.all)
        s.kept=[self.all]
    def finish(self,s):
        for i, line in enumerate([
            "Learning by choosing better splits.",
            "Learning by adjusting parameters using gradients.",
        ]):
            sub = self.subs[i]
            s.play(Transform(sub, txt( line, 21, MUTED, *sub.get_center()[:2], width=5.67,),), run_time=0.40,)

        s.play(FadeIn(txt( "Different algorithms. One goal: learning from data.", 28, INK, 0, -2.65,)), run_time=0.5,)
        s.pause()

        s.play(FadeIn(txt("Don't just use machine learning. Understand it.", 24, GOLD,0, -3.18,)),run_time=0.5,)

        # Display your GitHub profile beneath the final message.
        s.play(FadeIn(txt("github.com/ni8vik", 21, TEAL, 0, -3.65, mono=True,)), run_time=0.5,)
        s.wait(0.35)
        
            qr = github_qr( "https://github.com/ni8vik", size=1.05, x=5.65, y=-3.15,)

        s.play(FadeIn(qr), run_time=0.5)
     
def transition(s,road):
    s.heading("Decision Tree","A tree learns by choosing better questions.")
    s.note("But what if a model could learn by correcting its own mistakes?")
    s.end_page()
    road.leave(s,0)
    s.pause()
    road.enter(s,1)
    s.heading("Learning through gradients","Nanograd")
    s.play(FadeIn(txt("An automatic differentiation engine built from scratch.",32,INK,0,.2)),run_time=.45)
    s.pause()
    s.note("To understand how a neural network learns, we first need to understand change.")
    s.end_page()

qr = github_qr(
    "https://github.com/ni8vik",
    size=1.05,
    x=5.65,
    y=-3.15,
)

self.play(FadeIn(qr), run_time=0.5)