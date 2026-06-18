from title_optimizer.splitter import split_title, NAME_MAX_LEN, FEATURES_MAX_LEN


def test_short_title_is_left_untouched():
    title = "Maglia corta"
    name, features = split_title(title)
    assert name == title
    assert features == ""


def test_long_title_is_split_within_limits():
    title = (
        "Maglifilo - T-Shirt Donna a Manica Corta – Vestibilità Morbida e "
        "Traspirante, Stile Elegante e Confortevole Ideale per Primavera, "
        "Estate - Maglietta Donna in Viscosa con Scatola Regalo – Made in Italy"
    )
    name, features = split_title(title)
    assert len(name) <= NAME_MAX_LEN
    assert len(features) <= FEATURES_MAX_LEN
    assert name != ""
    assert features != ""


def test_panettone_example_fits_limits():
    title = (
        "FAH FAMILY AT HOME Stampo Mini Panettone 100 gr - 50pz, Pirottini "
        "Panettone Professionale di Carta Naturale di Pura Cellulosa, Forme "
        "di Cottura per Panettoni 100 g, Resistente al Calore 200°C"
    )
    name, features = split_title(title)
    assert len(name) <= NAME_MAX_LEN
    assert len(features) <= FEATURES_MAX_LEN
