"""Numerical examples. Run directly to regenerate the complete training record."""
import csv
from pathlib import Path
import numpy as np
import pandas as pd
from nanograd.engine import basis
from nanograd.nn import MLP
from tree_source import decisiontree, gain, best_split_numeric
SEED, EPOCHS, RATE = 7, 100, 0.15
INPUTS = [[-1, -1], [-1, 1], [1, -1], [1, 1]]
TARGETS = [-1, 1, 1, -1]
def forward(model):
    predictions = [model(row) for row in INPUTS]
    loss = sum((p-y)**2 for p, y in zip(predictions, TARGETS)) / len(TARGETS)
    return predictions, loss
def train():
    np.random.seed(SEED)
    model = MLP(2, [4, 1], activation="tanh")
    history = []
    weight = model.parameters()[0]
    for epoch in range(EPOCHS + 1):
        predictions, loss = forward(model)
        record = dict(epoch=epoch, loss=float(loss.value), weight=float(weight.value),
                      old_grad=float(weight.grad), predictions=[float(p.value) for p in predictions])
        history.append(record)
        if epoch == EPOCHS:
            break
        model.zero_grad()
        loss.backward()
        record["gradient"] = float(weight.grad)
        for param in model.parameters():
            param.value -= RATE * param.grad
    return history
def partition_data():
    rng = np.random.default_rng(0)
    rows = []
    while len(rows) < 64:
        point = np.round(rng.uniform(0.25, 7.85, 2), 1)
        if all(np.linalg.norm(point - other) > 0.38 for other in rows):
            rows.append(point)
    frame = pd.DataFrame(rows, columns=["X","Y"])
    labels = pd.Series([int((y >= 2.5 if x >= 3.5 else (y < 3.5 and x >= 1.5))) for x,y in rows])
    model = decisiontree().fit(frame, labels)
    assert np.array_equal(model.predict(frame), labels)
    return frame, labels, model.root
def thresholds():
    x = np.arange(1,21)
    y = np.array([0,0,1,0,0,0,1,0,0,0,1,0,1,1,1,0,1,1,1,1])
    ts = (x[1:]+x[:-1])/2
    scores = [gain(y,y[x>=t],y[x<t]) for t in ts]
    best, score = best_split_numeric(x,y)
    assert np.isclose(score,max(scores))
    return x,y,ts,np.array(scores),best
def graph_values():
    a,b,c = map(basis,[2,-3,10])
    m = a*b
    d = m+c
    d.backward()
    return dict(a=a,b=b,c=c,m=m,d=d)
HILLS = [(-0.2, 1.06, 0.90), (0.25, -1.02, 0.83)]
def bumps(x,y):
    return [a*np.exp(-4*((x-cx)**2+(y-cy)**2)) for cx,cy,a in HILLS]
def landscape(x,y):
    return 0.55*(x*x-1)**2 + 0.48*(y-0.42*x)**2 + 0.19*x + 0.23 + sum(bumps(x,y))
def gradient(x,y):
    extra = sum(-8*b*np.array([x-cx,y-cy]) for (cx,cy,_),b in zip(HILLS,bumps(x,y)))
    return extra + np.array([2.2*x*(x*x-1)-0.4032*(y-0.42*x)+0.19, 0.96*(y-0.42*x)])
LAND_RATE = 0.095
def trajectory(start):
    points=[np.array(start,dtype=float)]
    for _ in range(64):
        points.append(points[-1]-LAND_RATE*gradient(*points[-1]))
    return np.array(points)
if __name__ == "__main__":
    h=train()
    with Path(__file__).with_name("training.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["completed_epochs","mse","first_weight","previous_gradient","new_gradient","p00","p01","p10","p11"])
        for r in h:
            writer.writerow([r["epoch"],r["loss"],r["weight"],r["old_grad"],r.get("gradient",""),*r["predictions"]])
    print(h[0],h[-1])
