from theme import *
from experiment import EPOCHS, INPUTS, RATE, TARGETS, train
def network_diagram():
    layers=[VGroup(*[Circle(radius=.18,color=TEAL if j==0 else VIOLET,fill_color=PANEL,fill_opacity=1).move_to(pt(x,y)) for y in ys])
            for j,(x,ys) in enumerate([(-5.85,[.72,-.34]),(-3.85,[1.15,.52,-.12,-.75]),(-1.85,[.20])])]
    paths=[VGroup(*[arrow(a.get_right(),b.get_left(),VIOLET).set_opacity(.65) for a in left for b in right]) for left,right in zip(layers,layers[1:])]
    names=VGroup(*[txt(name,20,MUTED,x,1.77) for name,x in zip(["Inputs","Hidden layer","Output"],[-5.85,-3.85,-1.85])])
    return layers,paths,names
def network(s):
    s.heading("Nanograd  /  architecture","From a scalar to a network")
    layers,edges,names=network_diagram()
    data=[
        ("basis","engine.py  /  basis","self.value = value\nself._prev = set(_child)\nself.grad = 0","Each weight and bias is a scalar with a value and a gradient."),
        ("neuron","nn.py  /  neuron.__call__ · excerpt","output = sum(wi*xi for wi, xi in zip(self.weight, inputs))\noutput += self.bias","One neuron adds weighted inputs and its bias."),
        ("tanh","nn.py  /  activation · excerpt",'case "tanh":\n      return output.tanh()', "The hidden neurons use tanh to bend the input–output relationship."),
        ("layer","nn.py  /  layer.__call__","nout = [n(inputs) for n in self.neurons]\nreturn nout","Four neurons receive the same two inputs, each with its own parameters."),
        ("MLP","nn.py  /  MLP.__call__ · excerpt","current_value = inputs\nfor value in self.layers:\n      current_value = value(current_value)","The four hidden outputs feed one linear output neuron."),
        ("17 parameters","nn.py  /  MLP.parameters · excerpt","params = []\nfor layer_ in self.layers:\n      params.extend(layer_.parameters())\nreturn params","(2 weights + 1 bias) × 4 hidden neurons + (4 weights + 1 bias) = 17.")
    ]
    panel=None; stage=None
    for i,(tag,name,source,message) in enumerate(data):
        new=CodePanel(name,source,w=6.9,h=3.63,x=3.1,y=-.17)
        now=txt(tag,31,GOLD,-3.85,-2.16)
        actions=[FadeIn(new) if panel is None else ReplacementTransform(panel,new),FadeIn(now) if stage is None else ReplacementTransform(stage,now)]
        if i==0:actions.append(FadeIn(layers[1][0]))
        if i==1:actions.extend([FadeIn(layers[0]),FadeIn(names[0]),Create(edges[0][0]),Create(edges[0][4])])
        if i==2:actions.append(Indicate(layers[1][0],color=GOLD))
        if i==3:actions.extend([FadeIn(layers[1][1:]),FadeIn(names[1]),FadeIn(edges[0])])
        if i==4:actions.extend([FadeIn(layers[2]),FadeIn(names[2]),FadeIn(edges[1])])
        s.play(*actions,run_time=.48)
        s.note(message);panel,stage=new,now
    s.end_page()
def training(s):
    s.heading("Nanograd  /  training","What changes during one update?")
    layers,edges,names=network_diagram()
    src="predictions, loss = forward(model)\nmodel.zero_grad()\nloss.backward()\nfor param in model.parameters():\n    param.value -= RATE * param.grad"
    panel=CodePanel("experiment.py  /  train · excerpts",src,6.94,3.8,3.16,-.02)
    s.play(FadeIn(VGroup(*edges,*layers,names)),FadeIn(panel),run_time=.5)
    h=train(); r=h[1]; nxt=h[2]
    selected=edges[0][0]
    def label(msg,y=-1.98,col=INK):
        return txt(msg,24,col,-3.8,y,width=5.8,mono=True)
    state=label("One weight: w = 0.50")
    s.add(state)
    s.note("Warm-up: if loss = (w − 1)² at w = 0.50, its gradient is −1.")
    s.play(Transform(state,label("0.50 − 0.15 × (−1) = 0.65",col=GOLD)),run_time=.4)
    s.note("Loss falls from 0.25 to 0.1225. Now follow a real network weight.")
    mini=VGroup(*[VGroup(box(w,.40,color=BORDER),txt(text,17)).move_to(pt(x,-1.34))
        for x,w,text in [(-5.65,1.08,"ŷ, target"),(-3.85,1.48,"(ŷ − y)²"),(-1.95,1.23,"mean")]])
    links=VGroup(*[arrow(a.get_right(),b.get_left()) for a,b in zip(mini,mini[1:])])
    s.play(FadeIn(mini),FadeIn(links),run_time=.35)
    details=label("Full batch: four XOR inputs",-2.61,MUTED)
    s.add(details)
    hi=None
    steps=[
        (0,"Forward pass",f"ŷ₁ = {r['predictions'][0]:+.4f}","Show the first input (−1, −1). All four predictions enter the loss."),
        (0,"Mean squared error",f"target₁ = −1     MSE = {r['loss']:.4f}","Average the four squared prediction errors. This is training epoch 2."),
        (1,"Zero grad",f"dw: {r['old_grad']:+.5f} → 0","Clear the previous gradient. The weight keeps its value."),
        (2,"Backward pass",f"dw = {r['gradient']:+.5f}","Each path contributes to the gradient of the mean loss."),
        (4,"Parameter update",f"w: {r['weight']:+.5f} → {nxt['weight']:+.5f}","w_new = w_old − learning rate × gradient")]
    for j,(line,name,val,note) in enumerate(steps):
        new=panel.highlight(line)
        acts=[FadeIn(new) if hi is None else ReplacementTransform(hi,new),Transform(state,label(name,col=GOLD)),Transform(details,label(val,-2.61,PINK if j==1 else INK))]
        if j==0:acts.append(Succession(*[AnimationGroup(*[signal(e) for e in group]) for group in edges]))
        if j==1:acts.extend([Indicate(mini[1:],color=PINK),Succession(*[signal(e,color=PINK) for e in links])])
        if j in (2,4):acts.append(Indicate(selected,color=GOLD))
        if j==3:acts.append(Succession(*[AnimationGroup(*[signal(e,True,GOLD) for e in group]) for group in reversed(edges)]))
        s.play(*acts,run_time=.7);s.note(note);hi=new
    s.note(f"Next batch MSE = {nxt['loss']:.4f}. The first prediction moves to {nxt['predictions'][0]:+.4f}.")
    for j,duration in [(3,.58),(4,.45),(5,.35),(10,.25),(20,.2)]:
        s.play(Transform(state,label(f"Epoch {j} completed",col=GOLD)),Transform(details,label(f"MSE = {h[j]['loss']:.5f}",-2.61)),run_time=duration)
    s.pause();s.end_page()
def results(s):
    h=train()
    s.heading("Nanograd  /  measured results","Did the network learn XOR?")
    ax,ticks=numbered_axes([0,100,25],[-7,1,2],5.63,3.56,-3.2,-.33)
    # Negative y range puts Manim's horizontal axis at y=0. Draw the lower baseline.
    axes=VGroup(ax.y_axis,Line(ax.c2p(0,-7),ax.c2p(100,-7),color=MUTED,stroke_width=1.5))
    s.play(FadeIn(axes),FadeIn(ticks),FadeIn(txt("log₁₀(training MSE)",21,MUTED,-4.43,1.89)),
           FadeIn(txt("Completed epochs",20,MUTED,-3.12,-2.66)),run_time=.45)
    coords=[ax.c2p(r["epoch"],np.log10(r["loss"])) for r in h]
    path=VMobject(color=TEAL,stroke_width=4).set_points_as_corners(coords)
    counter=Integer(0,mob_class=Text,color=GOLD,font_size=25).move_to(pt(-.74,1.88))
    s.add(counter)
    panel=box(6.10,4.78,3.52,-.43)
    name=txt("Training predictions",27,INK,3.52,1.57)
    xs=[1.54,2.88,4.30,5.63]
    headers=VGroup(*[txt(v,18,MUTED,x,.78,mono=True) for x,v in zip(xs,["Input","Target","Before","After"])])
    left=VGroup();right=VGroup()
    for i,(row,target) in enumerate(zip(INPUTS,TARGETS)):
        y=.18-i*.62
        for x,v in zip(xs[:3],[f"({row[0]},{row[1]})",f"{target:+d}",f"{h[0]['predictions'][i]:+.3f}"]):
            left.add(txt(v,20,INK,x,y,mono=True))
        right.add(txt(f"{h[-1]['predictions'][i]:+.3f}",20,TEAL,xs[-1],y,mono=True))
    s.play(FadeIn(VGroup(panel,name,headers,left)),run_time=.5)
    s.note("New seeded run  •  XOR  •  2 → 4 → 1  •  17 parameters  •  learning rate 0.15")
    s.play(Create(path,rate_func=linear),ChangeDecimalToValue(counter,EPOCHS,rate_func=linear),run_time=2.7)
    s.play(FadeIn(right),run_time=.4)
    s.note(f"Training MSE fell from {h[0]['loss']:.5f} to {h[-1]['loss']:.3g} over 100 full-batch updates.")
    s.end_page()
