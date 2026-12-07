from collections import deque
from theme import *
from experiment import partition_data, thresholds
from tree_source import entropy, gini, predict_single
def diagram(root,x,y,w=6,h=3.5):
    """Space the leaves equally. A true comparison follows the left branch."""
    positions={}
    def place(node,path):
        if node.is_leaf:
            i=sum(n.is_leaf for n,_,_ in positions.values())
        else:
            i=(place(node.left,path+"T")+place(node.right,path+"F"))/2
        positions[path]=(node,i,len(path))
        return i
    place(root,"")
    count=sum(n.is_leaf for n,_,_ in positions.values())
    depth=max(d for _,_,d in positions.values())
    nodes,edges={},{}
    for path in sorted(positions,key=len):
        n,i,d=positions[path]
        loc=pt(x+(i/(count-1)-.5)*w,y+h/2-d*h/depth)
        color=CLASS[int(n.prediction)] if n.is_leaf else VIOLET
        name=str(int(n.prediction)) if n.is_leaf else f"{n.feature} ≥ {n.value:g}"
        panel=box(.52 if n.is_leaf else 1.50,.45,color=color)
        nodes[path]=VGroup(panel,txt(name,19,color if n.is_leaf else INK)).move_to(loc)
        if path:
            edges[path]=Line(nodes[path[:-1]].get_bottom(),nodes[path].get_top(),stroke_width=2,color=MUTED)
    return nodes,edges
def partition(s,seed_icon=None):
    frame,labels,root=partition_data()
    ax,ticks=numbered_axes([0,8,2],[0,8,2],5.65,4.0,-3.18,-.21)
    dots=VGroup(*[Dot(ax.c2p(x,y),radius=.059,color=CLASS[v]) for (x,y),v in zip(frame.values,labels)])
    axis_names=VGroup(txt("X",20,MUTED,.04,-2.19),txt("Y",20,MUTED,-6.05,2.00))
    nodes,edges=diagram(root,3.55,-.25,4.75,3.65)
    intro=ReplacementTransform(seed_icon,nodes[""]) if seed_icon is not None else FadeIn(nodes[""])
    s.play(intro,run_time=.55)
    s.play(FadeIn(title("Decision Tree","Four questions divide a plane")),Create(ax),FadeIn(ticks),FadeIn(axis_names),FadeIn(dots),run_time=.55)
    s.note("Class 0 is teal. Class 1 is pink. Each dot is one training example.")
    queue=deque([(root,"",(0,8,0,8))])
    while queue:
        node,path,(x0,x1,y0,y1)=queue.popleft()
        if node.is_leaf: continue
        t=node.value
        if node.feature=="X":
            ends=((t,y0),(t,y1))
            children=[(t,x1,y0,y1),(x0,t,y0,y1)]
        else:
            ends=((x0,t),(x1,t))
            children=[(x0,x1,t,y1),(x0,x1,y0,t)]
        line=Line(*(ax.c2p(*p) for p in ends),color=GOLD,stroke_width=3)
        acts=[Create(line),Indicate(nodes[path],color=GOLD)]
        for node2,direction,bounds in zip((node.left,node.right),"TF",children):
            child=path+direction
            acts.extend([Create(edges[child]),FadeIn(nodes[child])])
            if node2.is_leaf:
                l,r,b,u=bounds
                rect=Polygon(*(ax.c2p(i,j) for i,j in [(l,b),(r,b),(r,u),(l,u)]),
                             stroke_width=0,fill_color=CLASS[int(node2.prediction)],fill_opacity=.23).set_z_index(-1)
                acts.append(FadeIn(rect))
            else:queue.append((node2,child,bounds))
        s.play(*acts,run_time=.48)
        s.pause()
    s.end_page()
def impurity(s):
    s.heading("Decision Tree","How mixed is this group?")
    balls=VGroup(*[Dot(pt(-5.65+(i%8)*.68,.95-(i//8)*.65),radius=.19,color=TEAL) for i in range(32)])
    frame=box(6.1,3.25,-3.26,-.04)
    rows=VGroup(txt("Gini = 1 − Σ pᵢ²",31,INK,2.1,.71),txt("Entropy = −Σ pᵢ log₂(pᵢ)",28,INK,2.1,-.68))
    def stats(k):
        a=np.array([1]*k+[0]*(32-k))
        return VGroup(txt(f"{gini(a):.3f}",32,TEAL,5.6,.71,mono=True),
            txt(f"{abs(entropy(a)):.3f}",32,GOLD,5.6,-.68,mono=True),
            txt(f"{32-k} teal   /   {k} pink",25,MUTED,-3.25,-2.26))
    states=[stats(k) for k in range(33)]
    display=states[0].copy()
    s.play(FadeIn(frame),FadeIn(balls),FadeIn(rows),FadeIn(display),run_time=.45)
    s.note("Pick a dot without looking. When is its class hardest to guess?")
    for k in [8,16,24,32]:
        def update(_,alpha):
            j=k-8+round(8*alpha)
            for i in range(k-8,k): balls[i].set_color(PINK if i<j else TEAL)
            display.become(states[j])
        s.play(UpdateFromAlphaFunc(balls,update),run_time=.55)
        s.pause()
    s.end_page()
def splits(s):
    s.heading("Decision Tree","Which threshold earns the largest gain?")
    x,y,ts,gains,best=thresholds()
    to=lambda v:pt(-6.1+(v-1)*12.2/19,1.01)
    axis=Line(to(1),to(20),color=MUTED)
    ticks=VGroup(*[txt(v,18,MUTED).next_to(to(v),DOWN,buff=.12) for v in [1,5,10,15,20]])
    dots=VGroup(*[Dot(to(v)+UP*.24,radius=.112,color=CLASS[c]) for v,c in zip(x,y)])
    bars=VGroup()
    for i,g in enumerate(gains):
        height=max(.025,1.6*g/max(gains))
        bars.add(Rectangle(width=.37,height=height,stroke_width=0,fill_color=VIOLET,fill_opacity=.82).move_to(pt(-5.82+i*.643,-2.1+height/2)))
    best_idx=list(ts).index(best)
    label=txt("Gini gain at all 19 midpoints",21,MUTED,0,-2.58)
    s.play(FadeIn(VGroup(axis,ticks,dots,bars,label)),run_time=.55)
    s.note("Gain = parent impurity − weighted child impurity")
    marker=Line(to(ts[0])+DOWN*.1,to(ts[0])+UP*.70,color=GOLD)
    read=txt(f"t = {ts[0]:.1f}     gain = {gains[0]:.3f}",25,GOLD,0,.24,mono=True)
    s.add(marker,read)
    for i in [3,7,10,14,17,best_idx]:
        s.play(marker.animate.set_x(to(ts[i])[0]),Transform(read,txt(f"t = {ts[i]:.1f}     gain = {gains[i]:.3f}",25,GOLD,0,.24,mono=True)),Indicate(bars[i],color=GOLD),run_time=.38)
    s.play(bars[best_idx].animate.set_color(GOLD),run_time=.25)
    s.pause();s.end_page()
def recursion(s):
    _,_,root=partition_data()
    nodes,edges=diagram(root,-3.65,-.35,4.95,3.15)
    s.heading("Decision Tree","Build a branch, then follow it")
    texts=[
        ("notebook  /  impurity & gain · excerpt","prob = unique/ len(data)\nreturn 1 - np.sum(np.pow(prob, 2))"),
        ("notebook  /  gain · line wrapped","return method(parent) - sum(\n    len(i)/len(parent) * method(i)\n    for i in child\n)"),
        ("notebook  /  best_split_numeric","g = gain(label, left, right, method=method)\nif g > best_gain:\n      best_t, best_gain = t , g"),
        ("build  /  simplified call signatures","left_subtree = build(left_d, left_l, ...)\nright_subtree = build(right_d, right_l, ...)\nreturn Node(feature=col, value=value,\n            left=left_subtree,\n            right=right_subtree, ...)"),
        ("notebook  /  build · stopping rules","if col is None or g <= 0:\n      return Node(prediction=majority_helper(label))"),
        ("predict_single  /  simplified test","if root_node.is_leaf:\n    return root_node.prediction\nif test_is_true:\n    return predict_single(root_node.left, row)\nreturn predict_single(root_node.right, row)")]
    notes=["Count each class to calculate its share.","Weight each child by the fraction of samples it receives.","The winning feature and threshold become a question.","Build the true and false subtrees using only their own rows.","Stop at purity, depth or sample limits, or when no split helps.","Try X = 2, Y = 2. True goes left. False goes right."]
    for i,((name,src),message) in enumerate(zip(texts,notes)):
        panel=CodePanel(name,src,w=6.9,h=3.48,x=3.18,y=-.12)
        s.play(FadeIn(panel),run_time=.3)
        hi=panel.highlight(*({0:[1],1:[0,1,2],2:[1,2],3:[0,1],4:[1],5:[2,3,4]}[i]))
        acts=[FadeIn(hi)]
        if i==2: acts.append(FadeIn(nodes[""]))
        if i in (3,4):
            for path,n in nodes.items():
                if path and ((n[0].width>.9)==(i==3)):
                    acts+= [Create(edges[path]),FadeIn(n)]
        s.play(*acts,run_time=.45);s.note(message)
        if i==5:
            node=root; path=""
            row={"X":2,"Y":2}
            while not node.is_leaf:
                hit=row[node.feature]>=node.value
                path+="T" if hit else "F";node=node.left if hit else node.right
                s.play(edges[path].animate.set_color(GOLD),Indicate(nodes[path],color=GOLD),run_time=.42)
            assert node.prediction==predict_single(root,row)
            s.note(f"The leaf predicts class {node.prediction}.")
        s.play(FadeOut(panel),FadeOut(hi),run_time=.20)
    s.end_page()
