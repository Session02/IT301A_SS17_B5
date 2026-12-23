import copy

from len_xe import boarding_order

APP = [("07:05", "V512"), ("07:20", "V430"), ("08:00", "V601")]
COUNTER = [("07:05", "V108"), ("07:40", "V220"), ("09:10", "V305")]


def test_kich_ban_de():
    assert boarding_order(APP, COUNTER) == ["V512", "V108", "V430", "V220", "V601", "V305"]


def test_cung_gio_ung_dung_truoc_du_ma_ve_lon_hon():
    assert boarding_order([("07:05", "V900")], [("07:05", "V100")]) == ["V900", "V100"]


def test_mot_nguon_rong():
    assert boarding_order([], COUNTER) == ["V108", "V220", "V305"]
    assert boarding_order(APP, []) == ["V512", "V430", "V601"]
    assert boarding_order([], []) == []


def test_con_du_ve_o_mot_ben():
    assert boarding_order([("07:00", "A1")], [("08:00", "C1"), ("09:00", "C2"), ("10:00", "C3")]) == ["A1", "C1", "C2", "C3"]
    assert boarding_order([("08:00", "A1"), ("09:00", "A2"), ("10:00", "A3")], [("07:00", "C1")]) == ["C1", "A1", "A2", "A3"]


def test_khong_sua_hai_list_vao():
    app, counter = copy.deepcopy(APP), copy.deepcopy(COUNTER)
    boarding_order(app, counter)
    assert app == APP and counter == COUNTER


def test_khong_mat_khach_va_khong_lap():
    app = [("07:00", f"A{i}") for i in range(5)]
    counter = [("07:00", f"C{i}") for i in range(7)]
    order = boarding_order(app, counter)
    assert len(order) == 12 and len(set(order)) == 12
    assert order[:5] == [f"A{i}" for i in range(5)]
