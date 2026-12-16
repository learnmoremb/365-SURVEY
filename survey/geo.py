"""
Map data for the dashboard.

ZIMBABWE_OUTLINE is a simplified national border (about 35 points, the scale
of a 1:110m world map), as (longitude, latitude). It is accurate enough to
place depots, not for measuring distance.

DEPOT_COORDS are approximate locations (latitude, longitude) of the town or
suburb each customer service centre serves, for plotting only. Check them
against ZESA's own records before the results are published.
"""

ZIMBABWE_OUTLINE = [
    (31.19, -22.25), (30.66, -22.15), (30.32, -22.27), (29.84, -22.10), (29.43, -22.09),
    (28.79, -21.64), (28.02, -21.49), (27.73, -20.85), (27.72, -20.50), (27.30, -20.39),
    (26.16, -19.29), (25.85, -18.71), (25.65, -18.54), (25.26, -17.74), (26.38, -17.85),
    (26.71, -17.96), (27.04, -17.94), (27.60, -17.29), (28.47, -16.47), (28.83, -16.39),
    (28.95, -16.04), (29.52, -15.64), (30.27, -15.51), (30.34, -15.88), (31.17, -15.86),
    (31.64, -16.07), (31.85, -16.32), (32.33, -16.39), (32.85, -16.71), (32.85, -17.98),
    (32.65, -18.67), (32.61, -19.42), (32.77, -19.72), (32.66, -20.30), (32.51, -20.40),
    (32.24, -21.12), (31.19, -22.25),
]

# Box around greater Harare, drawn as an inset because its 12 depots are
# only a few kilometres apart.
HARARE_BOX = {"lon": (30.88, 31.32), "lat": (-18.08, -17.70)}

DEPOT_COORDS = {
    # Harare Region
    "CBD": (-17.83, 31.05), "Borrowdale": (-17.76, 31.10), "Mabvuku": (-17.84, 31.18),
    "Ruwa": (-17.89, 31.25), "Makoni": (-17.99, 31.06), "Zengeza": (-18.03, 31.09),
    "Mabelreign": (-17.78, 30.99), "Kuwadzana": (-17.83, 30.93), "Warren Park": (-17.84, 30.98),
    "Waterfalls": (-17.90, 31.04), "Southerton": (-17.87, 31.00), "Glenview": (-17.91, 30.96),
    # Eastern Region
    "Rusape": (-18.53, 32.13), "Nyanga": (-18.22, 32.75), "Mutare Urban": (-18.97, 32.67),
    "Mutare Environs": (-19.10, 32.50), "Chimanimani": (-19.80, 32.87), "Chipinge": (-20.19, 32.62),
    "Middle Sabbi": (-20.30, 32.30), "Chiredzi": (-21.05, 31.67), "Masvingo Urban": (-20.07, 30.83),
    "Masvingo Environs": (-20.20, 31.00), "Mashava": (-20.03, 30.48), "Gutu": (-19.65, 31.17),
    "Rutenga": (-21.25, 30.75),
    # Northern Region
    "Bindura": (-17.30, 31.33), "Concession": (-17.38, 30.95), "Mt Darwin": (-16.77, 31.58),
    "Mvurwi": (-17.03, 30.85), "Centenary": (-16.73, 31.12), "Marondera": (-18.19, 31.55),
    "Bromley": (-18.05, 31.37), "Mutoko": (-17.40, 32.23), "Juru": (-17.55, 31.65),
    "Kadoma": (-18.33, 29.92), "Chegutu": (-18.13, 30.14), "Beatrice": (-18.25, 30.85),
    "Norton": (-17.88, 30.70), "Chinhoyi": (-17.36, 30.20), "Mutorashanga": (-17.15, 30.67),
    "Mhangura": (-16.90, 30.15), "Karoi": (-16.81, 29.69), "Kariba": (-16.52, 28.80),
    # Southern Region
    "Gweru Urban": (-19.45, 29.82), "Gweru Environs": (-19.58, 29.68), "Kwekwe": (-18.93, 29.81),
    "Redcliff": (-19.03, 29.78), "Zvishavane": (-20.33, 30.07), "Mataga": (-20.60, 29.95),
    "Shurugwi": (-19.67, 30.00), "Chivhu": (-19.02, 30.89), "Mvuma": (-19.28, 30.53),
    "Nkayi": (-19.00, 28.90), "Gokwe": (-18.21, 28.93), "Nembudziya": (-17.90, 29.05),
    # Western Region
    "Western Area": (-20.15, 28.58), "Byo Environs": (-20.28, 28.72), "Plumtree": (-20.48, 27.82),
    "Maphisa": (-21.05, 28.47), "Tsholotsho Sub Depot": (-19.77, 27.75), "Gwanda": (-20.94, 29.01),
    "Esigodini": (-20.29, 28.93), "Filabusi": (-20.53, 29.28), "Beitbridge": (-22.13, 30.00),
    "Turk Mine": (-19.71, 28.83), "Hwange": (-18.36, 26.50), "Binga": (-17.62, 27.34),
    "Vic Falls": (-17.93, 25.84), "Lupane Sub Depot": (-18.93, 27.80),
}


def map_data():
    return {"outline": ZIMBABWE_OUTLINE, "harare_box": HARARE_BOX}
