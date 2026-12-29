exec(open("dard279c_package.py", encoding="utf-8").read().split("raw = open(sp")[0])
from shapely.geometry import box
w = box(22.66, 41.65, 22.95, 42.1)
a, b = Polygon(R["B"]), Polygon(R["F"])
gap = w.intersection(a.buffer(0.01).intersection(b.buffer(0.01))).difference(unary_union([a, b]))
print("gap km2 %.3f, overlap km2 %.3f, widest about %.0f m" % (gap.area*111*83*1000/1000, a.intersection(b).area*111*83, max([g.minimum_rotated_rectangle.exterior.distance(g.representative_point())*2*100000 for g in getattr(gap,"geoms",[gap]) if not g.is_empty] or [0])))
print([ (round(x,4),round(y,4)) for x,y in a.exterior.coords if w.contains(Point(x,y)) and x>22.7][:12]); print([(round(x,4),round(y,4)) for x,y in b.exterior.coords if w.contains(Point(x,y))][:14])
