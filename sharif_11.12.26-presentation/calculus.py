from theme import *
from experiment import graph_values
from nanograd.engine import basis
def derivative(s):
    s.heading("Nanograd  /  change","What does the slope at one point mean?")
    ax,ticks=numbered_axes([0,4,1],[0,16,4],5.35,3.8,-3.38,-.24)
    curve=ax.plot(lambda x:x*x,x_range=[0,4],color=VIOLET,stroke_width=5)
    h=ValueTracker(1.5)
    P=ax.c2p(2,4)
    def Q():return ax.c2p(2+h.get_value(),(2+h.get_value())**2)
    fixed=Dot(P,color=TEAL)
    moving=always_redraw(lambda:Dot(Q(),color=GOLD,radius=.076))
    change=always_redraw(lambda:VMobject(stroke_color=MUTED,stroke_width=2.5).set_points_as_corners([P,ax.c2p(2+h.get_value(),4),Q()]))
    def secant(t,color):
        slope=4+t
        return Line(ax.c2p(1.45,4-.55*slope),ax.c2p(3.65,4+1.65*slope),color=color,stroke_width=3)
    sec=always_redraw(lambda:secant(h.get_value(),GOLD))
    track=Line(pt(1,-1.44),pt(6,-1.44),color=BORDER,stroke_width=7)
    handle=always_redraw(lambda:Dot(track.point_from_proportion(np.clip(h.get_value()/1.5,0,1)),color=GOLD,radius=.11))
    def live(getter,x,y):
        n=DecimalNumber(getter(),num_decimal_places=3,mob_class=Text,font_size=29,color=GOLD).move_to(pt(x,y))
        n.add_updater(lambda m:m.set_value(getter()).move_to(pt(x,y)))
        return n
    panel=box(6.15,4.23,3.53,-.25)
    form=txt("Slope = Δy / Δx",31,INK,3.5,1.15)
    s.play(Create(ax),FadeIn(ticks),Create(curve),FadeIn(fixed),
           FadeIn(txt("f(x) = x²",25,VIOLET,-5.17,1.72)),FadeIn(txt("x",20,MUTED,-.42,-2.14)),
           FadeIn(txt("y",20,MUTED,-6.18,1.96)),FadeIn(panel),FadeIn(form),run_time=.7)
    labels=VGroup(txt("Secant slope",23,MUTED,2,.19),txt("Input step  h",23,MUTED,2,-.68),
        txt("0",19,MUTED,1,-1.87),txt("1.5",19,MUTED,6,-1.87))
    s.play(Create(change),Create(sec),FadeIn(moving),FadeIn(track),FadeIn(handle),FadeIn(labels),
           FadeIn(live(lambda:4+h.get_value(),5.3,.19)),FadeIn(live(h.get_value,5.3,-.68)),run_time=.5)
    dx=txt("Δx = h",18,GOLD).next_to((P+ax.c2p(3.5,4))/2,DOWN,buff=.12)
    dy=txt("Δy",18,GOLD).next_to((ax.c2p(3.5,4)+Q())/2,RIGHT,buff=.10)
    s.play(FadeIn(dx),FadeIn(dy),run_time=.25)
    s.note("Start at (2, 4). Move right by h. How much does the height change?")
    s.play(FadeOut(dx),FadeOut(dy),run_time=.2)
    for formula,end in [("Slope = [f(x + h) − f(x)] / h",.68),("f′(x) = limₕ→₀ [f(x + h) − f(x)] / h",.018)]:
        s.play(Transform(form,txt(formula,27,INK,3.5,1.15,width=5.63)),h.animate.set_value(end),run_time=1.35)
        s.pause()
    s.play(FadeOut(sec),Create(secant(0,TEAL)),Transform(form,txt("f′(x) = 2x",32,TEAL,3.5,1.15)),run_time=.72)
    s.note("The tangent is the limiting direction of the secants.")
    s.play(Transform(form,txt("f′(2) = 4",34,TEAL,3.5,1.15)),run_time=.6)
    s.note("A derivative measures how sensitive an output is to a small change in its input.")
    s.note("In a network, the input can be a weight and the output can be the loss.")
    s.end_page()
def computational_graph(s):
    s.heading("Nanograd  /  the engine","One graph carries values and gradients")
    values=graph_values()
    positions={"a":(-5.83,1.18),"b":(-5.83,-.10),"×":(-3.53,.55),"m":(-1.28,.55),
               "c":(-1.28,1.68),"+":(1.26,.84),"d":(4.0,.84)}
    nodes={};values_text={};grad_labels={}
    for k,(x,y) in positions.items():
        if k in values:
            shell=box(1.66,.92,x,y,color=BORDER)
            values_text[k]=txt(f"{k} = {values[k].value}",24,INK,x,y+.14)
            grad_labels[k]=txt(f"grad {values[k].grad:g}",18,GOLD,x,y-.22,mono=True)
            nodes[k]=shell
        else:
            nodes[k]=VGroup(Circle(radius=.31,color=VIOLET,fill_color=PANEL,fill_opacity=1),txt(k,27)).move_to(pt(x,y))
    pairs=[("a","×"),("b","×"),("×","m"),("m","+"),("c","+"),("+","d")]
    edges={p:arrow(nodes[p[0]].get_right(),nodes[p[1]].get_left()).set_opacity(.60) for p in pairs}
    s.play(FadeIn(VGroup(*edges.values())),FadeIn(VGroup(*nodes.values())),FadeIn(VGroup(*[values_text[k] for k in "abc"])),run_time=.65)
    panel=None
    def code(name,source,lines):
        nonlocal panel
        current=CodePanel(name,source,w=8.21,h=2.35,x=-2.39,y=-1.85,size=20)
        block=VGroup(current,current.highlight(*lines))
        if panel is None:s.play(FadeIn(block),run_time=.3)
        else:s.play(ReplacementTransform(panel,block),run_time=.35)
        panel=block
    status=txt("Forward values",27,TEAL,4.22,-1.35)
    rule=txt("d = a × b + c",25,INK,4.22,-2.03)
    s.add(status,rule)
    code("engine.py  /  basis.__init__ · excerpt","self.value = value\nself._prev = set(_child)\nself._op = _op\nself._label = _label\nself._backward = lambda : None\nself.grad = 0",[0,1])
    s.note("Each scalar remembers the operation and the parents that produced it.")
    for op,release,src,idx in [
        ("×","m","out = basis(self.value * other.value, (self, other), \"*\")",[0,1,2]),
        ("+","d","out = basis(self.value + other.value, (self, other), \"+\")",[3,4,5])]:
        code("engine.py  /  "+("__mul__" if op=="×" else "__add__"),src,[0])
        s.play(*[signal(edges[pairs[i]]) for i in idx[:2]],Indicate(nodes[op],color=TEAL),run_time=.55)
        s.play(signal(edges[pairs[idx[2]]]),FadeIn(values_text[release]),run_time=.45);s.pause()
    code("engine.py  /  backward · DFS excerpt","if data not in visited:\n      visited.add(data)\n      for child in data._prev:\n            build_topo(child)\n      topo.append(data)",[2,3,4])
    s.note("Visit parents before appending each result. Reverse that list to send gradients back.")
    code("engine.py  /  backward · excerpts","self.grad = 1\n\nfor value in reversed(topo):\n      value._backward()",[0,2,3])
    s.play(Transform(status,txt("Backward gradients",26,GOLD,4.22,-1.35)),Transform(rule,txt("∂d / ∂d = 1",26,INK,4.22,-2.03)),FadeIn(grad_labels["d"]),run_time=.45)
    s.pause()
    for op,keys,indices,src,explain in [
        ("+","mc",[5,3,4],"def _backward():\n      self.grad += out.grad\n      other.grad += out.grad","Addition passes the arriving gradient to both parents."),
        ("×","ab",[2,0,1],"def _backward():\n      self.grad += other.value * out.grad\n      other.grad += self.value * out.grad","Multiply the incoming gradient by the other input's value.")]:
        code("engine.py  /  "+("__add__" if op=="+" else "__mul__"),src,[1,2])
        s.play(Transform(rule,txt("1 × 1 = 1" if op=="+" else "1 × (−3) = −3",25,INK,4.22,-2.03)),signal(edges[pairs[indices[0]]],True,GOLD),Indicate(nodes[op],color=GOLD),run_time=.5)
        s.play(*[signal(edges[pairs[i]],True,GOLD) for i in indices[1:]],*[FadeIn(grad_labels[k]) for k in keys],run_time=.6)
        s.note(explain)
    x=basis(3);z=x*x;z.backward()
    code("Shared input  /  executable example","x = basis(3)\nz = x * x\nz.backward()",[1,2])
    s.play(Transform(status,txt("Two paths to x",25,GOLD,4.22,-1.35)),Transform(rule,txt(f"3 + 3 = {x.grad}",28,INK,4.22,-2.03)),run_time=.4)
    s.note("The same scalar fills both multiplication inputs. Each += contributes 3.")
    s.end_page()
