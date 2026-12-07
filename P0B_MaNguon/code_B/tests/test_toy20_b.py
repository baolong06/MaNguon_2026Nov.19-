"""Kiểm thử bộ đo phía đầu vào (bài B) trên toy20: mọi số kỳ vọng ở đây được TÍNH TAY trong file 03 (P0B_03)."""
import json, os, shutil, sys, tempfile
import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from p0b import conditions, strata, toymodels, score, did, stats_b, prepare          # noqa: E402
from recbole_adapter import make_atomic                                                 # noqa: E402

# tên ↔ item_idx của toy20 (remap theo id gốc tăng dần)
IDX = dict(A1=1, A2=2, A3=3, A4=4, D1=5, D2=6, D3=7, D4=8, N1=9, L1=10, L2=11, L3=12)
NAME = {v: k for k, v in IDX.items()}


@pytest.fixture(scope="module")
def pair(tmp_path_factory):
    out = tmp_path_factory.mktemp("toy20")
    prepare.make_pair(os.path.join(ROOT, "data", "toy20", "yoochoose-clicks-toy20.dat"), str(out), 2, 4, 2, 0.2, 4)
    P = conditions.load_pair(str(out / "unified"), str(out / "unified_rho0"), "test")
    P["root"] = str(out)
    return P


@pytest.fixture(scope="module")
def S(pair):
    return strata.build(pair["inst"], pair["cold"], pair["stats"])


@pytest.fixture(scope="module")
def phis(pair, S):
    W_rows = S[S["K"] != strata.COLD_TARGET].reset_index(drop=True)
    out = {}
    for m, M in toymodels.MODELS.items():
        p0, ref = M().fit(pair["train_p0"], pair["n_items"]), M().fit(pair["train_ref"], pair["n_items"])
        out[m] = score.phi_table(W_rows, S, p0.score, ref.score, pair["n_items"], pair["cand"], Ks=(3,), model=m)
    return out


# ---------- GĐ0–GĐ1: hai hợp đồng dữ liệu ----------
def test_pair_contract(pair):
    assert pair["cfg_p0"]["removed_train_events"] == 8
    assert pair["cfg_p0"]["dropped_train_sessions"] == [6, 14, 15]          # S07, S15, S16
    assert {NAME[i] for i in pair["cold"]} == {"D4", "L3", "N1", "A4"}
    assert [NAME[i] for i in pair["cand"]] == ["A1", "A2", "A3", "D1", "D2", "D3", "L1", "L2"]
    assert len(pair["train_p0"]) == 12 and len(pair["train_ref"]) == 15
    assert [NAME[i] for i in pair["train_p0"][-1]] == ["D1", "A2", "A3"]      # S14 sau khi xóa D4 → cặp kề giả D1→A2
    assert [NAME[i] for i in pair["train_ref"][-1]] == ["D4", "L3"]           # S16 còn nguyên ở tham chiếu


def test_ref_must_share_manifest(pair, tmp_path):
    bad = tmp_path / "bad"
    shutil.copytree(os.path.join(pair["root"], "unified_rho0"), bad)
    m = pd.read_csv(bad / "split_manifest.csv")
    m.loc[m.index[-1], "fold"] = "valid"                                      # đổi fold một phiên
    m.to_csv(bad / "split_manifest.csv", index=False)
    with pytest.raises(RuntimeError):
        conditions.load_pair(os.path.join(pair["root"], "unified"), str(bad), "test")


# ---------- GĐ2: phân tầng ----------
def test_strata(S):
    got = [(NAME[t], k) for t, k in zip(S["target"], S["K"])]
    assert got == [("D1", "K0"), ("D4", "cold_target"), ("A3", "K2"), ("A2", "K3"), ("A1", "K1"), ("N1", "cold_target")]
    W = S[S["K"] != "cold_target"]
    assert [list(map(NAME.get, p)) for p in W["prefix_strip"]] == [["D2"], ["D2", "D1"], [], ["A2"]]
    assert W["dist"].tolist()[1:] == [1, 1, 2]
    prev = strata.prevalence(S)
    assert prev.loc[0, ["K0", "K1", "K2", "K3"]].tolist() == [0.25] * 4 and prev.attrs["n_cold_target"] == 2
    assert prev.loc[0, "excluded_std"] == 0.25


def test_stratum_rules():
    c = {8}
    assert strata.stratum([6], c) == "K0" and strata.stratum([8], c) == "K3"
    assert strata.stratum([6, 8], c) == "K2" and strata.stratum([8, 6], c) == "K1" and strata.stratum([8, 6, 8], c) == "K2"
    assert strata.dist_to_end([8, 2, 1], c) == 3 and strata.dist_to_end([2, 1], c) is None


# ---------- GĐ3: hai mô hình đếm ----------
def test_count_tables(pair):
    p0 = toymodels.MLast().fit(pair["train_p0"], pair["n_items"]); ref = toymodels.MLast().fit(pair["train_ref"], pair["n_items"])
    assert p0.N[IDX["D1"], IDX["A2"]] == 5 and ref.N[IDX["D1"], IDX["A2"]] == 4       # +1 do cặp kề giả ở S14
    assert p0.N[IDX["D1"], IDX["D1"]] == 1 and ref.N[IDX["D1"], IDX["D1"]] == 0       # S09 = [D1, D1] sau khi xóa D4
    assert p0.N[IDX["D4"]].sum() == 0
    assert {NAME[j]: int(v) for j, v in enumerate(ref.N[IDX["D4"]]) if v} == {"D1": 1, "A2": 1, "L3": 1}
    a0 = toymodels.MAll().fit(pair["train_p0"], pair["n_items"]); ar = toymodels.MAll().fit(pair["train_ref"], pair["n_items"])
    assert {NAME[j]: int(v) for j, v in enumerate(ar.C[IDX["D4"]]) if v} == {"A1": 1, "A2": 2, "A3": 1, "D1": 3, "D2": 1, "L3": 1}
    cand = pair["cand"]
    assert np.array_equal(a0.C[np.ix_(cand, cand)], ar.C[np.ix_(cand, cand)])     # giữa item ấm: hai train như nhau


# ---------- GĐ4: (b, τ) và chỉ số @3 ----------
HAND = {  # (model, cond, đích) -> (b, τ, HR@3, RR@3); None = N/A
    ("M-last", "strip", "D1"): (0, 0, 1, 1), ("M-last", "keep", "D1"): (0, 0, 1, 1), ("M-last", "ref", "D1"): (0, 0, 1, 1),
    ("M-last", "strip", "A3"): (1, 2, 2 / 3, (1 / 2 + 1 / 3) / 3), ("M-last", "keep", "A3"): (0, 7, 3 / 8, (1 + 1 / 2 + 1 / 3) / 8),
    ("M-last", "ref", "A3"): (2, 5, 1 / 6, (1 / 3) / 6),
    ("M-last", "strip", "A2"): None, ("M-last", "keep", "A2"): (0, 7, 3 / 8, (1 + 1 / 2 + 1 / 3) / 8), ("M-last", "ref", "A2"): (0, 1, 1, 0.75),
    ("M-last", "strip", "A1"): (1, 0, 1, 0.5), ("M-last", "keep", "A1"): (1, 0, 1, 0.5), ("M-last", "ref", "A1"): (1, 0, 1, 0.5),
    ("M-all", "strip", "D1"): (0, 0, 1, 1), ("M-all", "keep", "D1"): (0, 0, 1, 1), ("M-all", "ref", "D1"): (0, 0, 1, 1),
    ("M-all", "strip", "A3"): (1, 0, 1, 0.5), ("M-all", "keep", "A3"): (1, 0, 1, 0.5), ("M-all", "ref", "A3"): (1, 1, 1, (1 / 2 + 1 / 3) / 2),
    ("M-all", "strip", "A2"): None, ("M-all", "keep", "A2"): (0, 7, 3 / 8, (1 + 1 / 2 + 1 / 3) / 8), ("M-all", "ref", "A2"): (1, 0, 1, 0.5),
    ("M-all", "strip", "A1"): (1, 3, 2 / 4, (1 / 2 + 1 / 3) / 4), ("M-all", "keep", "A1"): (1, 3, 2 / 4, (1 / 2 + 1 / 3) / 4),
    ("M-all", "ref", "A1"): (1, 2, 2 / 3, (1 / 2 + 1 / 3) / 3),
}


def test_phi_hand_vs_machine(phis):
    n = 0
    for (m, cond, tname), exp in HAND.items():
        r = phis[m][(phis[m]["cond"] == cond) & (phis[m]["target"] == IDX[tname])].iloc[0]
        if exp is None:
            assert r["NA"] and np.isnan(r["HR@3"])
        else:
            assert (r["b"], r["tau"]) == exp[:2]
            assert r["HR@3"] == pytest.approx(exp[2], abs=1e-12) and r["RR@3"] == pytest.approx(exp[3], abs=1e-12)
        n += 1
    assert n == 24


# ---------- GĐ5: D_k, Δ_k và các đại lượng ----------
def _tab(phis, m, metric):
    W = score.wide(phis[m], metric)
    return W, pd.concat([did.did(W, c, B=500, seed=0) for c in ("strip", "keep")]).set_index(["cond", "K"])


@pytest.mark.parametrize("m,metric,exp", [
    ("M-last", "HR@3", {("strip", "K1"): 0, ("strip", "K2"): 0.5, ("keep", "K1"): 0, ("keep", "K2"): 5 / 24, ("keep", "K3"): -0.625}),
    ("M-last", "RR@3", {("strip", "K1"): 0, ("strip", "K2"): 5 / 18 - 1 / 18, ("keep", "K2"): 11 / 48 - 1 / 18, ("keep", "K3"): 11 / 48 - 0.75}),
    ("M-all", "HR@3", {("strip", "K1"): -1 / 6, ("strip", "K2"): 0, ("keep", "K3"): -0.625}),
    ("M-all", "RR@3", {("strip", "K1"): 5 / 24 - 5 / 18, ("strip", "K2"): 0.5 - 5 / 12, ("keep", "K3"): 11 / 48 - 0.5}),
])
def test_did_hand(phis, m, metric, exp):
    W, T = _tab(phis, m, metric)
    assert T.loc[("strip", "K0"), "D"] == 0 and T.loc[("keep", "K0"), "D"] == 0
    assert np.isnan(T.loc[("strip", "K3"), "D"]) and T.loc[("strip", "K3"), "n_defined"] == 0
    for key, v in exp.items():
        assert T.loc[key, "Delta"] == pytest.approx(v, abs=1e-12)


def test_rq_b3_b4_and_ablation(phis):
    W = score.wide(phis["M-last"], "HR@3")
    smk = did.strip_minus_keep(W, B=500)
    assert smk["n"] == 2 and smk["delta"] == pytest.approx(((2 / 3 - 3 / 8) + 0) / 2) and smk["equivalent"] is False
    g = {c: did.gap(W, c, B=500)["delta"] for c in ("strip", "keep", "ref")}
    assert g["strip"] == pytest.approx(1 - (2 / 3 + 1) / 2) and g["keep"] == pytest.approx(1 - (3 / 8 + 1) / 2) and g["ref"] == pytest.approx(1 - (1 / 6 + 1) / 2)
    dist = did.by_distance(W, "strip", B=500).set_index("dist")
    assert dist.loc["1", "Delta"] == pytest.approx(0.5) and dist.loc["2", "Delta"] == pytest.approx(0) and np.isnan(dist.loc["3", "Delta"])
    one = did.single_numbers(score.wide(phis["M-last"], "RR@3"))
    assert one["strip"]["n"] == 3 and one["keep"]["n"] == 4
    assert one["strip"]["mean"] == pytest.approx((1 + 5 / 18 + 0.5) / 3) and one["ref"]["mean"] == pytest.approx((1 + 1 / 18 + 0.75 + 0.5) / 4)
    pl = did.placebo_k0(W, "strip", "target_group", B=500).set_index("group")
    assert pl.loc["warm", "n"] == 1 and pl.loc["warm", "D"] == 0
    assert np.isnan(did.placebo_contrast(W, "strip", "target_group", "warm", "long-tail", B=500)["delta"])  # nhóm rỗng → NaN
    assert np.isnan(did.delta_standardized(W, "strip")["K1"])                                             # near-cold vắng ở K0


# ---------- Thống kê trên dữ liệu tổng hợp có đáp án ----------
def test_stats_synthetic():
    s = np.repeat(np.arange(40), 2)
    d = np.where(s % 2 == 0, 0.30, 0.10)                       # trung bình 0,20; mọi phiên dương
    r = stats_b.signflip(d, s, B=4000, seed=1)
    assert r["delta"] == pytest.approx(0.20) and r["p"] < 0.001 and r["lo"] > 0
    t = stats_b.tost(np.full(80, 0.002) + (s % 2) * 0.001, s, eps=0.01, B=2000)
    assert t["equivalent"] is True
    t2 = stats_b.tost(d, s, eps=0.01, B=2000)
    assert t2["equivalent"] is False
    a = np.r_[np.ones(20), np.zeros(20)]; ina = np.r_[np.ones(20, bool), np.zeros(20, bool)]
    bd = stats_b.boot_diff(a, ina, ~ina, np.arange(40), B=2000)
    assert bd["delta"] == 1 and bd["lo"] == 1 and bd["p"] < 0.01
    with pytest.raises(ValueError):
        stats_b.boot_diff(np.r_[np.nan, a[1:]], ina, ~ina, np.arange(40))
    assert np.allclose(stats_b.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])


def test_seed_average(phis):
    p = phis["M-last"]
    q = p.copy(); q["HR@3"] = q["HR@3"] * 0.5
    avg = score.average_over_seeds([p, q], "HR@3")
    assert np.allclose(avg["HR@3"].to_numpy(), p["HR@3"].to_numpy() * 0.75, equal_nan=True)


def test_cold_target_guard(pair, S):
    bad = S.copy()                                             # đưa nhầm đích cold vào bộ đo phía đầu vào
    m = toymodels.MLast().fit(pair["train_p0"], pair["n_items"])
    with pytest.raises(ValueError):
        score.phi_table(bad, bad, m.score, m.score, pair["n_items"], pair["cand"], Ks=(3,))


# ---------- Bước B-P3: tám kiểm tra toàn vẹn ----------
def test_integrity(pair, tmp_path):
    from p0b import integrity
    rep = integrity.check(pair["root"], str(tmp_path))
    assert [r["id"] for r in rep] == list(range(1, 9)) and all(r["passed"] for r in rep)
    v = pd.read_csv(tmp_path / "instances_strata_valid.csv")
    assert v["K"].tolist() == ["cold_target", "K2", "cold_target", "K3"]              # S17, S18


# ---------- Bộ chuyển đổi RecBole: ràng buộc từ vựng ----------
def test_atomic_vocab(pair, tmp_path):
    rep = make_atomic.build(os.path.join(pair["root"], "unified"), os.path.join(pair["root"], "unified_rho0"), str(tmp_path), "toy20")
    assert rep["strip"]["vocab_cold"] == []                                           # Q-strip: không mã cold nào
    assert rep["strip"]["dropped_empty_prefix"]["test"] == 1                          # [D4] → A2 (K3)
    assert rep["strip"]["dropped_empty_prefix"]["valid"] == 1                         # [A4, N1] → A1 (K3 ở valid)
    # Q-keep: mã cold có mặt trong tiền tố valid ([L2, L3] → L1; [A4, N1] → A1) và test (D4)
    assert sorted(NAME[i] for i in rep["keep"]["vocab_cold"]) == ["A4", "D4", "L3", "N1"]
    assert sorted(NAME[i] for i in rep["ref"]["vocab_cold"]) == ["A4", "D4", "L3", "N1"]  # tham chiếu: D4, L3, A4 có lượt train
    for c in ("strip", "keep", "ref"):
        assert rep[c]["cold_as_target_eval"] == []                                    # mã cold KHÔNG bao giờ là đích
    assert rep["strip"]["rows"]["test"] == 3 and rep["keep"]["rows"]["test"] == 4


def test_p0base_v12_rounding_and_frozen_hashes(pair):
    """D06/D07: làm tròn số nguyên nửa lên; toy20 giữ nguyên khóa băm so với v1.1 (19/11/2026)."""
    from p0base.prep import round_half_up
    assert [round_half_up(n, 0.1) for n in (5, 15, 19, 25, 12345)] == [1, 2, 2, 3, 1235]
    assert [round_half_up(m, 0.2) for m in (12, 13)] == [2, 3]
    cfg = json.load(open(os.path.join(pair["root"], "unified", "split_config.json")))
    assert (cfg["p0base_version"], cfg["hash_manifest"], cfg["hash_cold"]) == ("1.2.1", "89b0c78b356598a7", "c839694344d35a5a")


def test_d07a_sampled_without_train_is_natural():
    """D07a: item bị rút nhưng không có lượt train cả khi ρ = 0 → nhãn natural; mọi item sampled có lượt train ở ρ = 0."""
    from p0base.prep import split_and_cold
    sess = [[1, 2], [2, 3], [3, 4], [1, 4], [2, 4], [1, 3], [3, 2], [4, 1], [1, 5], [5, 2]]   # item 5 chỉ ở 2 phiên cuối (valid/test)
    inter = pd.DataFrame([(i + 1, it) for i, s_ in enumerate(sess) for it in s_], columns=["session_idx", "item_idx"])
    smap = pd.DataFrame({"session_idx": range(1, 11)})
    _, _, cold, cfg = split_and_cold(inter, smap, rho=1.0, seed=4)       # rút toàn bộ 5 item
    org = dict(zip(cold["item_idx"], cold["origin"]))
    assert org[5] == "natural" and all(org[i] == "sampled" for i in (1, 2, 3, 4))
    assert (cfg["k_cold"], cfg["n_sampled"]) == (5, 4)


def test_fingerprint_toy20(pair):
    """D11(b): fingerprint theo id gốc khớp toy20 tính tay (I_cold = {D4, L3} sampled, N1 natural, A4 cascade)."""
    from p0b.fingerprint import fingerprint
    fp = fingerprint(os.path.join(pair["root"], "unified"))
    assert fp["n_cold_by_origin"] == {"cascade": 1, "natural": 1, "sampled": 2}
    assert fp["n_items"] == 12 and sum(fp["n_sessions_by_fold"].values()) == 19
    assert all(len(fp[k]) == 64 for k in ("sha_items", "sha_sessions", "sha_cold"))


def test_d32_truncate_keeps_tail(pair, tmp_path, monkeypatch):
    """D32: item_id_list chỉ giữ MAX_LEN sản phẩm cuối; số dòng không đổi."""
    full = make_atomic.build(os.path.join(pair["root"], "unified"), os.path.join(pair["root"], "unified_rho0"), str(tmp_path / "a"), "toy20")
    monkeypatch.setattr(make_atomic, "MAX_LEN", 2)
    cut = make_atomic.build(os.path.join(pair["root"], "unified"), os.path.join(pair["root"], "unified_rho0"), str(tmp_path / "b"), "toy20")
    for c in ("strip", "keep", "ref"):
        assert cut[c]["rows"] == full[c]["rows"] and cut[c]["at_max_len"]["train"] > 0
        for f in ("train", "valid", "test"):
            ra = [l.split("\t") for l in open(tmp_path / "a" / f"toy20_{c}" / f"toy20_{c}.{f}.inter")][1:]
            rb = [l.split("\t") for l in open(tmp_path / "b" / f"toy20_{c}" / f"toy20_{c}.{f}.inter")][1:]
            assert all(b[1].split() == a[1].split()[-2:] and b[2] == a[2] for a, b in zip(ra, rb))


def test_d31_bert4rec_keeps_first_item(pair, tmp_path):
    """D31: BERT4RecP0B không bỏ sản phẩm đầu. Trên [a,b,c] nó cho đúng điểm của bản gốc trên [x,a,b,c]
    (bản gốc bỏ x); với chuỗi đầy, hai bản trùng nhau."""
    import logging, torch
    from recbole.config import Config
    from recbole.data import create_dataset
    from recbole.model.sequential_recommender.bert4rec import BERT4Rec
    from recbole.data.interaction import Interaction
    from recbole_adapter.models import BERT4RecP0B
    make_atomic.build(os.path.join(pair["root"], "unified"), os.path.join(pair["root"], "unified_rho0"), str(tmp_path), "toy20")
    cfg = Config(model="BERT4Rec", dataset="toy20_keep", config_dict=dict(
        data_path=str(tmp_path), benchmark_filename=["train", "valid", "test"], alias_of_item_id=["item_id_list"],
        USER_ID_FIELD="session_id", load_col={"inter": ["session_id", "item_id_list", "item_id"]},
        MAX_ITEM_LIST_LENGTH=5, train_neg_sample_args=None, loss_type="CE", state="ERROR", seed=1, reproducibility=True))
    logging.disable(logging.CRITICAL)
    ds = create_dataset(cfg)
    torch.manual_seed(1)
    orig = BERT4Rec(cfg, ds).eval()
    fix = BERT4RecP0B(cfg, ds).eval()
    fix.load_state_dict(orig.state_dict())
    seq, pos = fix.reconstruct_test_data(torch.tensor([[3, 0, 0, 0, 0]]), torch.tensor([1]))
    assert seq.tolist() == [[3, fix.mask_token, 0, 0, 0]] and pos.tolist() == [1]
    f = lambda m, s, n: m.full_sort_predict(Interaction({"item_id_list": torch.tensor(s), "item_length": torch.tensor(n)}))
    with torch.no_grad():
        assert torch.allclose(f(fix, [[2, 3, 4, 0, 0]], [3]), f(orig, [[9, 2, 3, 4, 0]], [4]), atol=1e-5)
        assert torch.allclose(f(fix, [[1, 2, 3, 4, 5]], [5]), f(orig, [[1, 2, 3, 4, 5]], [5]), atol=1e-5)
        assert not torch.allclose(f(fix, [[2, 3, 4, 0, 0]], [3]), f(orig, [[2, 3, 4, 0, 0]], [3]))
        it = Interaction({"item_id_list": torch.tensor([[2, 3, 4, 0, 0]]), "item_length": torch.tensor([3]), "item_id": torch.tensor([7])})
        assert torch.allclose(fix.predict(it), f(fix, [[2, 3, 4, 0, 0]], [3])[:, 7], atol=1e-5)


@pytest.mark.parametrize("model,cond", [("SRGNN", "strip"), ("BERT4Rec", "keep"), ("SASRec", "ref")])
def test_train_eval_toy20(pair, tmp_path, model, cond):
    """G2: train_eval chạy trọn trên CPU; (b, τ) khớp đúng tình huống qua rows_<fold>.txt; mọi b + τ < |I \\ I_cold|."""
    from recbole_adapter import train_eval
    name = os.path.basename(pair["root"])
    make_atomic.build(os.path.join(pair["root"], "unified"), os.path.join(pair["root"], "unified_rho0"), str(tmp_path / "atomic"), name)
    cfg = tmp_path / "cfg.json"
    cfg.write_text(json.dumps(dict(data_root=pair["root"], out_dir=str(tmp_path))))
    path, rec = train_eval.run(str(cfg), model, cond, 1, 2, 1e-3, 16, 0.0 if model == "SRGNN" else 0.2, curve=True, cpu=True, ks=(3,))
    n_cand = len(pair["cand"])
    v = pd.read_csv(tmp_path / "bt" / f"{model}_{cond}_s1_e2_lr0.001_h16_r{0.0 if model == 'SRGNN' else 0.2}.valid.csv")
    S_v = strata.build(pd.read_csv(os.path.join(pair["root"], "unified", "instances_valid.csv")), pair["cold"], pair["stats"])
    expect = S_v[(S_v["K"] != strata.COLD_TARGET) & ~((S_v["K"] == "K3") & (cond == "strip"))]["row"].tolist()
    assert v["row"].tolist() == expect
    assert ((v["b"] + v["tau"]) < n_cand).all() and (v["b"] >= 0).all()
    assert len(rec["curve"]) == 2 and "valid_HR@3" in rec["curve"][0] and os.path.exists(path)
    if cond == "strip":                                    # từ vựng strip = I \ I_cold → RecBole cho cùng HR@3, MRR@3
        for f in ("valid", "test"):
            assert abs(rec["recbole_eval_strip"][f]["hit@3"] - rec["summary"][f]["HR@3"]) < 1e-4
            assert abs(rec["recbole_eval_strip"][f]["mrr@3"] - rec["summary"][f]["MRR@3"]) < 1e-4


def test_tune_toy20(pair, tmp_path):
    """D19: lưới 8 cấu hình, chấm valid mỗi epoch, không chấm test; chọn theo HR valid; chạy lại thì bỏ qua cấu hình đã xong."""
    from p0b import tune
    name = os.path.basename(pair["root"])
    make_atomic.build(os.path.join(pair["root"], "unified"), os.path.join(pair["root"], "unified_rho0"), str(tmp_path / "atomic"), name)
    cfg = tmp_path / "cfg.json"
    cfg.write_text(json.dumps(dict(data_root=pair["root"], out_dir=str(tmp_path))))
    out = tune.tune(str(cfg), "SRGNN", max_epochs=2, cpu=True, ks=(3,))
    cur = pd.read_csv(tmp_path / "tune" / "SRGNN_curves.csv")
    assert len(cur) == 16 and sorted(cur["cfg_id"].unique()) == list(range(8)) and out["complete"]
    best = cur.sort_values(["valid_HR@3", "valid_MRR@3", "epoch", "cfg_id"], ascending=[False, False, True, True]).iloc[0]
    assert (out["selected"]["cfg_id"], out["selected"]["E_star"]) == (best["cfg_id"], best["epoch"])
    assert not list((tmp_path / "bt").glob("*.test.csv"))                         # không chấm test khi tinh chỉnh
    n_runs = len(list(tmp_path.glob("run_*.json")))
    tune.tune(str(cfg), "SRGNN", max_epochs=2, cpu=True, ks=(3,))                 # chạy tiếp: không huấn luyện lại
    assert len(list(tmp_path.glob("run_*.json"))) == n_runs


def test_main_toy20(pair, tmp_path):
    """G4 (D20): chạy chính với cấu hình và E* đóng băng, đủ seed × điều kiện, chấm valid và test; chạy tiếp được.
    strip seed 1 tái lập đúng HR valid của lần tinh chỉnh tại E*."""
    from p0b import tune, main
    name = os.path.basename(pair["root"])
    make_atomic.build(os.path.join(pair["root"], "unified"), os.path.join(pair["root"], "unified_rho0"), str(tmp_path / "atomic"), name)
    cfg = tmp_path / "cfg.json"
    cfg.write_text(json.dumps(dict(data_root=pair["root"], out_dir=str(tmp_path))))
    sel = tune.tune(str(cfg), "SRGNN", max_epochs=2, cpu=True, ks=(3,))
    chk = main.main(str(cfg), "SRGNN", seeds=(1, 2), cpu=True, ks=(3,))
    runs = pd.read_csv(tmp_path / "main" / "SRGNN_runs.csv")
    assert len(runs) == 6 and set(runs["cond"]) == {"strip", "keep", "ref"} and (runs["epochs"] == sel["selected"]["E_star"]).all()
    assert all((tmp_path / b).exists() for b in runs["bt_test"])
    s1 = runs[(runs["cond"] == "strip") & (runs["seed"] == 1)].iloc[0]
    assert s1["valid_HR@3"] == pytest.approx(sel["valid"]["HR@3"], abs=1e-12)
    assert set(chk["cells"]) == {"strip", "keep", "ref"} and chk["cells"]["strip"]["seeds"] == [1, 2]
    n_runs = len(list(tmp_path.glob("run_*.json")))
    main.main(str(cfg), "SRGNN", seeds=(1, 2), cpu=True, ks=(3,))
    assert len(list(tmp_path.glob("run_*.json"))) == n_runs


def test_g5_toy20(pair, tmp_path):
    """G5 (D21, D23): φ từ (b, τ) trung bình qua seed khớp tóm tắt của G4; strip thiếu đúng K3; họ khẳng định đủ 5 phép
    mỗi tập kèm Holm; bỏ seed (độ nhạy) đổi đúng điều kiện được chọn."""
    from p0b import integrity, tune, main, g5
    cfg = tmp_path / "cfg.json"
    cfg.write_text(json.dumps(dict(data_root=pair["root"], out_dir=str(tmp_path), B=50, boot_seed=0, eps=0.01)))
    integrity.check(pair["root"], str(tmp_path))
    for m in g5.MODELS:
        tune.tune(str(cfg), m, max_epochs=1, cpu=True, ks=(3,))
        main.main(str(cfg), m, seeds=(1, 2), cpu=True, ks=(3,))
    runs = pd.read_csv(tmp_path / "main" / "SRGNN_runs.csv")
    W, seeds = g5.phi_wide(str(tmp_path), "SRGNN", "HR@3")
    for c in g5.CONDS:
        assert W[c].mean() == pytest.approx(runs[runs["cond"] == c]["test_HR@3"].mean())
    assert W.loc[W["strip"].isna(), "K"].eq("K3").all() and seeds["strip"] == [1, 2]
    W1, s1 = g5.phi_wide(str(tmp_path), "SRGNN", "HR@3", drop={"strip": (2,)})
    assert s1["strip"] == [1] and W1["keep"].equals(W["keep"]) and W1["ref"].equals(W["ref"])
    tabs, paths = g5.run([str(cfg)], B=50, od=str(tmp_path / "g5"))
    c = tabs["confirmatory"]
    assert len(c) == 5 and (c["p_holm"] >= c["p"]).all() and len(paths) == 1
    assert set(tabs["h4"]["model"]) == set(g5.MODELS) and len(tabs["h3"]) == 4
    assert len(tabs["standardized"]) == 16 and (tmp_path / "g5" / "inputs_sha256.txt").exists()
    ext, _ = g5.run([str(cfg)], B=50, od=str(tmp_path / "g5_ext"), models=("BERT4Rec",))   # cách chạy SASRec (khám phá)
    assert "confirmatory" not in ext and set(ext["h4"]["model"]) == {"BERT4Rec"} and len(ext["h2"]) == 4
    assert not (tmp_path / "g5_ext" / "sensitivity.csv").exists()
    assert list(ext["h3"]["quantity"].unique()) == ["Delta_K1(BERT4Rec)-Delta_K1(SRGNN)", "Delta_K2(BERT4Rec)-Delta_K2(SRGNN)"]
    assert ext["did"].equals(tabs["did"][tabs["did"]["model"] == "BERT4Rec"].reset_index(drop=True))


def test_delta_standardized_ci():
    """Δ*_k có CI: ước lượng điểm trùng delta_standardized; CI chứa ước lượng; nhóm đều giữa tầng thì Δ* = Δ."""
    rng = np.random.default_rng(1)
    n = 3000
    W = pd.DataFrame(dict(session_idx=rng.integers(0, 600, n), K=rng.choice(["K0", "K1", "K2"], n, p=[.5, .3, .2]),
                          target_group=rng.choice(["warm", "long-tail", "near-cold"], n, p=[.6, .3, .1])))
    W["ref"] = rng.random(n)
    W["strip"] = W["ref"] - 0.1 * (W["K"] == "K2") - 0.05 * (W["target_group"] == "long-tail") + rng.normal(0, .1, n)
    t = did.delta_standardized_ci(W, "strip", B=500, seed=0)
    pt = did.delta_standardized(W, "strip")
    for r in t.itertuples():
        assert r.Delta_std == pytest.approx(pt[r.K] if r.K in pt else pt["K2"] - pt["K1"]) and r.lo <= r.Delta_std <= r.hi
    ti = t.set_index("K")
    assert ti.loc["K2-K1", "Delta_std"] == pytest.approx(pt["K2"] - pt["K1"])
    k2 = ti.loc["K2"]
    assert k2["lo"] < -0.1 + 0.03 and k2["hi"] > -0.1 - 0.03                    # Δ*_K2 quanh −0,1
    W2 = W.assign(target_group="warm")                                         # một nhóm: Δ* = Δ
    dd = did.did(W2, "strip", B=200, seed=0).set_index("K")
    t2 = did.delta_standardized_ci(W2, "strip", B=200, seed=0).set_index("K")
    assert t2.loc["K2", "Delta_std"] == pytest.approx(dd.loc["K2", "Delta"])
