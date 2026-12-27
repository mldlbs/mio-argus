"""M662 Part A: small learned probe/mechanism-adaptive policy on synthetic dynamics (M658).
Trains a tiny MLP (<3k params) to correct LS gain from two-probe (k=5,k=10) observations and
predict mechanism flags; compares against fixed-probe and LS online baselines on paired
synthetic episodes (base/holdout). No collection, no GIMP training.
Prereg: results/paper/M662_PREREG.md.
"""
import json
import math
import random
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m662_learned_probe_policy.json"
CKPT = ROOT / "artifacts/computer_use/m5v/phase1_screenshot_target_v1/m662_probe_policy.pt"
W = 392
N_TRAIN = 4000
N_EVAL = 1000


def response(delta_keys, g, mech, x_cur):
    sign = 1.0 if delta_keys >= 0 else -1.0
    k = abs(delta_keys)
    p = float(mech.get("p_nonlin", 1.0))
    d = g * k * ((k / 5.0) ** (p - 1.0)) if k > 0 else 0.0
    d *= sign
    if mech.get("boundary_clamp"):
        if x_cur + d < 20:
            d = 20 - x_cur
        elif x_cur + d > W - 20:
            d = (W - 20) - x_cur
    return d


def make_episode(rng, split):
    g = rng.uniform(0.10, 0.60) * (rng.uniform(0.6, 2.0) if split == "holdout" else 1.0)
    mech = {"p_nonlin": rng.uniform(0.7, 1.5) if split == "holdout" else 1.0,
            "boundary_clamp": (rng.random() < 0.25) if split == "holdout" else False,
            "delay_prob": rng.choice([0.0, 0.08, 0.15]) if split == "holdout" else 0.0}
    keys_true = rng.uniform(5, 50)
    sign = 1.0 if rng.random() < 0.5 else -1.0
    d_total = sign * g * keys_true
    x0 = rng.uniform(max(40.0, 30 - d_total), min(W - 40.0, W - 30 - d_total))
    xt = x0 + d_total
    return {"split": split, "g": g, "mech": mech, "x0": x0, "xt": xt, "keys_true": keys_true}


def probe_obs(ep, rng, ks):
    """Run probe doses ks (list) toward target; return observed progress list and final x."""
    g, mech, xt = ep["g"], ep["mech"], ep["xt"]
    x = ep["x0"]
    direction = 1.0 if xt > x else -1.0
    obs = []
    for k in ks:
        d_prev = xt - x
        x += response(direction * k, g, mech, x)
        x = max(0.0, min(float(W), x))
        d_now = xt - x
        progress = d_prev - d_now
        if mech["delay_prob"] and rng.random() < mech["delay_prob"]:
            progress = 0.0
        obs.append(progress)
    return obs, x


def features_from_probes(d0, obs1, obs2):
    d_after = d0 - obs1 - obs2
    r = obs2 / (2.0 * obs1 + 1e-3) if obs1 > 0.05 else 0.0
    r = max(-2.0, min(4.0, r))
    f = [d0 / 50.0, obs1 / 10.0, obs2 / 10.0, d_after / 50.0,
         1.0 if abs(obs1) < 0.1 else 0.0, 1.0 if abs(obs2) < 0.1 else 0.0, r]
    return f


class ProbePolicy(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(7, 32), nn.ReLU(), nn.Linear(32, 32), nn.ReLU(), nn.Linear(32, 4))

    def forward(self, x):
        out = self.net(x)
        corr = 0.7 * torch.tanh(out[:, 0])
        aux_logits = out[:, 1:4]
        return corr, aux_logits


def build_train_data(rng):
    xs, ycorr, yaux = [], [], []
    for i in range(N_TRAIN):
        split = "base" if i % 2 == 0 else "holdout"
        ep = make_episode(rng, split)
        d0 = ep["xt"] - ep["x0"]
        obs, _ = probe_obs(ep, rng, [5, 10])
        obs1, obs2 = obs
        f = features_from_probes(d0, obs1, obs2)
        g_ls = (5.0 * obs1 + 10.0 * obs2) / (25.0 + 100.0)
        if g_ls <= 1e-3:
            g_ls = max(obs1 / 5.0, obs2 / 10.0, 1e-3)
        yc = math.log(max(1e-3, ep["g"]) / max(1e-3, g_ls))
        yc = max(-0.7, min(0.7, yc))
        delay_flag = 1.0 if (abs(obs1) < 0.1 or abs(obs2) < 0.1) else 0.0
        nonlin_flag = 1.0 if abs(float(ep["mech"]["p_nonlin"]) - 1.0) > 0.12 else 0.0
        bound_flag = 1.0 if ep["mech"]["boundary_clamp"] else 0.0
        xs.append(f)
        ycorr.append(yc)
        yaux.append([delay_flag, nonlin_flag, bound_flag])
    return (torch.tensor(xs, dtype=torch.float32), torch.tensor(ycorr, dtype=torch.float32),
            torch.tensor(yaux, dtype=torch.float32))


def run_fixed_probe(ep, rng):
    g, mech, xt = ep["g"], ep["mech"], ep["xt"]
    x = ep["x0"]
    tol = g * 1.0
    direction = 1.0 if xt > x else -1.0
    total_keys = 0
    obs1, x = probe_obs(ep, rng, [5])
    obs1 = obs1[0]
    x_after1 = x
    total_keys += 5
    pkk_hat = abs(obs1) / 5.0
    if pkk_hat < 0.12:
        obs2, _ = None, None
        # second probe from current x: construct mini ep state by simulating
        d_prev = xt - x
        x += response(direction * 5, g, mech, x)
        x = max(0.0, min(float(W), x))
        progress = d_prev - (xt - x)
        if mech["delay_prob"] and rng.random() < mech["delay_prob"]:
            progress = 0.0
        total_keys += 5
        pkk_hat = abs(obs1 + progress) / 10.0
    pkk_hat = max(pkk_hat, 1e-3)
    for _ in range(2):
        if abs(xt - x) <= tol:
            break
        keys = int(round((xt - x) / pkk_hat))
        keys = max(-30, min(30, keys))
        if keys == 0:
            keys = 1 if xt > x else -1
        x += response(keys, g, mech, x)
        x = max(0.0, min(float(W), x))
        total_keys += abs(keys)
    return {"success": bool(abs(xt - x) <= tol), "total_keys": int(total_keys),
            "g_hat": round(pkk_hat, 4), "gain_rel_err": round(abs(pkk_hat - g) / g, 4)}


def run_ls_online(ep, rng):
    g, mech, xt = ep["g"], ep["mech"], ep["xt"]
    x = ep["x0"]
    tol = g * 1.0
    direction = 1.0 if xt > x else -1.0
    obs = []
    total_keys = 0

    def do(keys):
        nonlocal x, total_keys
        d_prev = xt - x
        x += response(keys, g, mech, x)
        x = max(0.0, min(float(W), x))
        progress = d_prev - (xt - x)
        if mech["delay_prob"] and rng.random() < mech["delay_prob"]:
            progress = 0.0
        total_keys += abs(keys)
        obs.append((keys, progress))
        return progress

    do(int(direction * 5))
    if abs(obs[-1][1]) / 5.0 < 0.12:
        do(int(direction * 5))
    num = sum(k * d for k, d in obs)
    den = sum(k * k for k, d in obs)
    g_hat = num / den if den > 0 and num > 1e-4 else max(1e-3, max(abs(d) for _, d in obs) / 5.0)
    g_hat = max(1e-3, g_hat)
    for _ in range(2):
        if abs(xt - x) <= tol:
            break
        keys = int(round((xt - x) / g_hat))
        keys = max(-30, min(30, keys))
        if keys == 0:
            keys = 1 if xt > x else -1
        do(keys)
        num = sum(k * d for k, d in obs)
        den = sum(k * k for k, d in obs)
        if den > 0 and num > 1e-4:
            g_hat = max(1e-3, num / den)
    return {"success": bool(abs(xt - x) <= tol), "total_keys": int(total_keys),
            "g_hat": round(g_hat, 4), "gain_rel_err": round(abs(g_hat - g) / g, 4)}


def run_learned(ep, rng, model, dev):
    g, mech, xt = ep["g"], ep["mech"], ep["xt"]
    x = ep["x0"]
    tol = g * 1.0
    d0 = xt - x
    direction = 1.0 if d0 > 0 else -1.0
    obs = []
    total_keys = 0

    def do(keys):
        nonlocal x, total_keys
        d_prev = xt - x
        x += response(keys, g, mech, x)
        x = max(0.0, min(float(W), x))
        progress = d_prev - (xt - x)
        if mech["delay_prob"] and rng.random() < mech["delay_prob"]:
            progress = 0.0
        total_keys += abs(keys)
        obs.append((keys, progress))
        return progress

    # probes: k=5 and k=10 toward target (signed keys)
    p1 = do(int(direction * 5))
    p2 = do(int(direction * 10))
    f = torch.tensor([features_from_probes(d0, p1, p2)], dtype=torch.float32, device=dev)
    with torch.no_grad():
        corr, aux_logits = model(f)
        corr = float(corr.item())
        delay_prob = float(torch.sigmoid(aux_logits[0, 0]).item())
    num = sum(k * d for k, d in obs)
    den = sum(k * k for k, d in obs)
    g_ls = num / den if den > 0 and num > 1e-4 else max(1e-3, max(abs(p1) / 5.0, abs(p2) / 10.0))
    g_ls = max(1e-3, g_ls)
    if delay_prob > 0.5 and abs(p1) < 0.1 and abs(p2) < 0.1:
        p3 = do(int(direction * 5))
    g_hat = max(1e-3, g_ls * math.exp(corr))
    corr_fixed = corr
    for _ in range(3):
        if abs(xt - x) <= tol:
            break
        keys = int(round((xt - x) / g_hat))
        keys = max(-30, min(30, keys))
        if keys == 0:
            keys = 1 if xt > x else -1
        do(keys)
        num = sum(k * d for k, d in obs)
        den = sum(k * k for k, d in obs)
        if den > 0 and num > 1e-4:
            g_ls = max(1e-3, num / den)
            g_hat = max(1e-3, g_ls * math.exp(corr_fixed))
    return {"success": bool(abs(xt - x) <= tol), "total_keys": int(total_keys),
            "g_hat": round(g_hat, 4), "gain_rel_err": round(abs(g_hat - g) / g, 4)}


def summarize(eps, key):
    n = len(eps)
    succ = sum(1 for e in eps if e[key]["success"])
    keys = float(np.mean([e[key]["total_keys"] for e in eps]))
    gerr = float(np.median([e[key]["gain_rel_err"] for e in eps]))
    return {"n": n, "success_n": succ, "success_le1key_rate": round(succ / n, 4),
            "total_keys_mean": round(keys, 2), "gain_rel_err_median": round(gerr, 4)}


def main():
    t0 = time.time()
    rng = random.Random(20261227 + 11)
    torch.manual_seed(0)
    np.random.seed(0)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    Xtr, yc, ya = build_train_data(rng)
    print(f"[data] train n={Xtr.shape[0]} elapsed={round(time.time()-t0,1)}s", flush=True)
    model = ProbePolicy().to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    Xt = Xtr.to(dev)
    yct = yc.to(dev)
    yat = ya.to(dev)
    bce = nn.BCEWithLogitsLoss()
    for ep in range(200):
        perm = torch.randperm(Xt.shape[0], device=dev)
        tot = 0.0
        nb = 0
        for i in range(0, Xt.shape[0], 64):
            idx = perm[i:i + 64]
            opt.zero_grad()
            corr, aux = model(Xt[idx])
            loss = nn.functional.mse_loss(corr, yct[idx]) + 0.2 * bce(aux, yat[idx])
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(idx)
            nb += len(idx)
        if ep == 0 or (ep + 1) % 50 == 0 or ep == 199:
            print(f"[train {ep+1}/200] loss={round(tot/nb,5)} elapsed={round(time.time()-t0,1)}s", flush=True)
    model.eval()
    train_s = round(time.time() - t0, 1)

    # paired evaluation episodes
    eval_rng = random.Random(20261227 + 55)
    eval_sets = {split: [make_episode(eval_rng, split) for _ in range(N_EVAL)] for split in ["base", "holdout"]}
    results = {}
    for split in ["base", "holdout"]:
        eps = eval_sets[split]
        rr = random.Random(1000 + (0 if split == "base" else 1))
        fixed = [run_fixed_probe(e, rr) for e in eps]
        rr = random.Random(2000 + (0 if split == "base" else 1))
        ls = [run_ls_online(e, rr) for e in eps]
        rr = random.Random(3000 + (0 if split == "base" else 1))
        learned = [run_learned(e, rr, model, dev) for e in eps]
        for name, lst in [("fixed_probe", fixed), ("ls_online", ls), ("learned_probe", learned)]:
            results[f"{split}_{name}"] = summarize(eps, None) if False else {
                "n": len(lst),
                "success_n": sum(1 for x in lst if x["success"]),
                "success_le1key_rate": round(sum(1 for x in lst if x["success"]) / len(lst), 4),
                "total_keys_mean": round(float(np.mean([x["total_keys"] for x in lst])), 2),
                "gain_rel_err_median": round(float(np.median([x["gain_rel_err"] for x in lst])), 4),
            }
            print(split, name, results[f"{split}_{name}"], flush=True)

    ho_fixed = results["holdout_fixed_probe"]["success_le1key_rate"]
    ho_ls = results["holdout_ls_online"]["success_le1key_rate"]
    ho_learn = results["holdout_learned_probe"]["success_le1key_rate"]
    keys_learn = results["holdout_learned_probe"]["total_keys_mean"]
    keys_base = max(results["holdout_fixed_probe"]["total_keys_mean"], results["holdout_ls_online"]["total_keys_mean"])
    keys_min = min(results["holdout_fixed_probe"]["total_keys_mean"], results["holdout_ls_online"]["total_keys_mean"])
    synth_pass = bool((ho_learn >= max(ho_fixed, ho_ls) + 0.02) or
                      (ho_learn >= max(ho_fixed, ho_ls) and keys_learn <= keys_min - 1.0))
    CKPT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "n_params": n_params, "arch": "m662_probe_mlp",
                "version": "m662_learned_probe_policy"}, CKPT)
    res = {
        "status": "ok",
        "meta": {"note": "M662 Part A small learned probe/mechanism-adaptive policy (<3k params MLP) on synthetic M658 "
                         "dynamics: two probes k=5,k=10 -> features 7 -> gain correction (tanh ±0.7) + aux "
                         "delay/nonlin/boundary logits; trained 4000 episodes base+holdout; evaluated paired 1000 "
                         "episodes base/holdout vs fixed-probe and LS online baselines; 0 collection, no GIMP training",
                 "params": n_params, "train_seconds": train_s, "elapsed_seconds": round(time.time() - t0, 1),
                 "device": str(dev), "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/"),
                 "synthetic_holdout_acceptance": {
                     "criterion": "holdout learned success >= max(fixed,ls)+0.02 OR (success >= max and keys <= min-1)",
                     "holdout_fixed_success": ho_fixed, "holdout_ls_success": ho_ls,
                     "holdout_learned_success": ho_learn,
                     "holdout_learned_keys": keys_learn, "holdout_min_baseline_keys": keys_min,
                     "pass": synth_pass},
                 },
        "results": results,
        "verdict": "662-partA-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[synth_pass]", synth_pass, "elapsed", round(time.time() - t0, 1), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
