from radmapper.gui.models import Wall, CriticalPoint, ISource, RadioactiveMaterial, CT, Xray, CompositeMaterial, Isotope


class Layout:
    Walls: list[Wall]
    Sources: list[ISource]
    CriticalPoints: list[CriticalPoint]
    Isotopes: list[Isotope]
    Materials: list[CompositeMaterial]
    Scale: float
    DoseMap: dict