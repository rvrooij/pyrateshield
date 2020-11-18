from svglib import svglib
import matplotlib.pyplot as plt
import matplotlib.transforms
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas
import numpy as np
from skimage import draw
from skimage import morphology

#fn = "unittests.svg"
fn = "AZU/azu.svg"

def _getPoints(shape, transforms):
    name = shape.__class__.__name__    

    if name == "Rect" or name =="Image":        
        x = shape.x
        y = shape.y
        w = shape.width
        h = shape.height
        PX = [x, x+w, x+w, x]
        PY = [y, y, y+h, y+h]
    elif name =="Path" or name =="NoStrokePath":
        PX = shape.points[::2]
        PY = shape.points[1::2]
    elif name == "Ellipse":
        circle = [[np.cos(t), np.sin(t)] for t in np.linspace(0, 2*np.pi, 12, endpoint=False)]
        circle = np.array(circle)        
        PX = shape.rx * circle[:,0] + shape.cx
        PY = shape.ry * circle[:,1] + shape.cy
    elif name == "String":
        #     Start  , Text direction
        PX = [shape.x, shape.x+1]
        PY = [shape.y, shape.y]
    else:
        raise NotImplementedError

    if hasattr(shape, "transform"):
        transforms.append(shape.transform)

    mat = np.identity(3)
    for tr in reversed(transforms):
        arr = np.array([
            [tr[0],tr[2],tr[4]],
            [tr[1],tr[3],tr[5]],
            [    0,    0,    1],
        ])        
        mat = np.dot(arr, mat)

    for i in range(len(PX)):
        PX[i], PY[i], _ = np.dot(mat, np.array([PX[i], PY[i],1], dtype=float))

    return PX, PY, mat


def getShapes(group, level=0, transforms=[]):
    transforms.append(group.transform)

    for child in group.contents:
        name = child.__class__.__name__
        #print("-"*level, name)
        
        if hasattr(child, "contents"):
             yield from getShapes(child, level+1, transforms[:])
        else:
            try:
                PX, PY, mat = _getPoints(child, transforms[:])            
            except NotImplementedError:
                print(name, "not implemented")
            else:
                yield child, PX, PY, mat


def get_contents(fn):
    open(fn).close()# Check if file exists    
    rlg = svglib.svg2rlg(fn)
    bounds = rlg.getBounds()
    
    text_items = []
    wall_items = []
    image_items = []
    for shape, PX, PY, mat in getShapes(rlg):        
        sc = None
        if hasattr(shape, "strokeColor") and shape.strokeColor is not None:
            sc = shape.strokeColor.rgba()

        fc = None
        if hasattr(shape, "fillColor") and shape.fillColor is not None:
            fc = list(shape.fillColor.rgb())
            if hasattr(shape, "fillOpacity"): 
                fc.append(shape.fillOpacity)

        closed = True
        if hasattr(shape, "operators") and shape.operators[-1] != 3:
            closed = False


        # Text
        if hasattr(shape, "text"):
            rotation = np.degrees( np.arctan2(PY[1]-PY[0], PX[1]-PX[0]) )
            text_items.append((PX[0], PY[0], shape.text, rotation, fc, shape.fontSize))
        
        # Image
        elif hasattr(shape, "path"):          
            extent = [
                shape.x, shape.x+shape.width, 
                shape.y, shape.y+shape.height
            ]            
            img = plt.imread(shape.path)            
            image_items.append((img, extent, mat))
        
        # Path, Rect, Ellipse
        else:
            px = [int(round(x)) for x in PX]
            py = [int(round(y)) for y in PY]        
            wall_items.append((px, py, closed, sc, fc, shape.strokeWidth))

    return text_items, wall_items, image_items, bounds


def plot_items(text_items, wall_items, image_items, bounds):
    x, y, w, h = bounds
    
    fig = plt.figure()
    ax = fig.add_subplot()
    
    for (img, extent, mat) in image_items:
        tr = matplotlib.transforms.Affine2D(mat)
        ax.imshow(img, interpolation='bilinear',
            extent=extent, transform=tr+ax.transData)
    
    for (px, py, text, rotation, fc, size) in text_items:
        ax.text(px, py, text, rotation=rotation, c=fc, size=size, rotation_mode="anchor", ha="left", va="bottom")

    img = np.zeros((int(np.ceil(h)), int(np.ceil(w)), 4))
    xmin, ymin, xmax, ymax = np.inf, np.inf, -np.inf, -np.inf
    for PX, PY, closed, sc, fc, strokewidth in wall_items:
        xmin = min(min(PX), xmin)
        ymin = min(min(PY), ymin)
        xmax = max(max(PX), xmax)
        ymax = max(max(PY), ymax)
        
        if fc:
            rr, cc = draw.polygon(PY, PX, shape=img.shape)
            img[rr, cc] = fc
        if sc:
            str_pt = 72/25.4 * strokewidth # 72pt = 25.4mm
            n_dil = int(round(str_pt))
            
            temp = np.zeros((img.shape[0],img.shape[1]), dtype=int)
            if closed:
                PX.append(PX[0]); PY.append(PY[0])
            
            for i in range(len(PX)-1):
                rr, cc = draw.line(PY[i], PX[i], PY[i+1], PX[i+1])
                temp[rr, cc] = 1            
            
            if n_dil:
                temp = morphology.dilation(temp, np.ones((n_dil, n_dil)))

            img[temp>0] = sc

    ax.imshow(img)    
    
    ax.set_xlim(min(xmin, x), max(xmax,x+w))
    ax.set_ylim(min(ymin, y), max(ymax,y+h))   
    ax.set_aspect(1)
    plt.show()


if __name__ == "__main__":    
    text_items, wall_items, image_items, bounds = get_contents(fn)
         
    plot_items(text_items, wall_items, image_items, bounds)
    
    

