"""Numerical checks for the examples shown on screen. Run with python verify.py."""
from experiment import *
from tree_source import entropy,gini,mask_helper,predict_multiple
frame,labels,root=partition_data()
frame2,labels2,_=partition_data()
assert frame.equals(frame2) and labels.equals(labels2)
assert len(frame)==64 and len(frame.drop_duplicates())==64
assert np.array_equal(predict_multiple(root,frame),labels)
def verify_tree(n,rows,y):
    if n.is_leaf:
        assert all(y==n.prediction)
        return []
    mask=mask_helper(rows[n.feature].to_numpy(),n.value,False)
    assert 0<mask.sum()<len(mask)
    return [n.feature]+verify_tree(n.left,rows[mask],y[mask])+verify_tree(n.right,rows[~mask],y[~mask])
assert sorted(verify_tree(root,frame,labels))==['X','X','Y','Y']
for k in range(33):
    y=np.array([1]*k+[0]*(32-k))
    p=k/32
    assert np.isclose(gini(y),2*p*(1-p))
    assert np.isclose(entropy(y),-sum(i*np.log2(i) for i in [p,1-p] if i>0))
_,_,threshold,gains,best=thresholds()
assert best==threshold[np.argmax(gains)]==12.5
v=graph_values()
assert {k:(n.value,n.grad) for k,n in v.items()}==dict(a=(2,-3),b=(-3,2),c=(10,1),m=(-6,1),d=(4,1))
x=basis(3);z=x*x;z.backward()
assert x.grad==6
h=train()
assert len(h)==101 and len(MLP(2,[4,1]).parameters())==17
for a,b in zip(h,h[1:]):
    assert np.isclose(b['weight'],a['weight']-RATE*a['gradient'])
    assert np.isclose(a['loss'],np.mean((np.array(a['predictions'])-TARGETS)**2))
assert h[-1]['loss']<2e-7
ends=[]
for start in [(1.42,-.8),(-1.4,1.23)]:
    path=trajectory(start)
    assert all(landscape(*q)<=landscape(*p) for p,q in zip(path,path[1:]))
    for xy in path[::8]:
        numerical=[(landscape(*(xy+step))-landscape(*(xy-step)))/2e-5 for step in np.eye(2)*1e-5]
        assert np.allclose(numerical,gradient(*xy),atol=1e-6)
    H=np.array([(gradient(*(path[-1]+step))-gradient(*(path[-1]-step)))/2e-5 for step in np.eye(2)*1e-5])
    assert np.linalg.norm(gradient(*path[-1]))<.01 and min(np.linalg.eigvalsh(H))>0
    ends.append(landscape(*path[-1]))
assert ends[0]>ends[1]
print("Passed: repeatable scatter, four fitted splits, all impurity states and gains, backward gradients, XOR history and both 3D paths.")
