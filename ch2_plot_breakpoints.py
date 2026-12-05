from pathlib import Path
import matplotlib

# Dùng backend không giao diện (Agg) để lưu ảnh trực tiếp, không bật cửa sổ popup
matplotlib.use("Agg")

import numpy as np
import matplotlib.pyplot as plt

# Lưu ảnh trực tiếp trong cùng thư mục chứa tệp .py này
OUT_DIR = Path(__file__).resolve().parent


def plot_fig_2_2():
    """Vẽ và lưu Hình 2.2: Hàm điều chỉnh trọng số x^t(e4) theo ngân sách t."""
    t_grid = np.linspace(0.0, 7.5, 400)
    c_e4, xbar_e4 = 4.0, 1.0
    bp_e4 = c_e4 * xbar_e4
    xt_e4 = np.minimum(xbar_e4, t_grid / c_e4)

    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    ax.plot(
        t_grid,
        xt_e4,
        color="#1b4f72",
        lw=2.5,
        label=r"$x^t(e_4) = \min\left(\overline{x}(e_4), \frac{t}{c(e_4)}\right)$",
    )
    ax.axvline(
        bp_e4,
        color="#d62728",
        ls="--",
        lw=1.4,
        label=r"Điểm gãy tại $t = c(e_4)\overline{x}(e_4) = 4{,}0$",
    )
    ax.scatter([bp_e4], [xbar_e4], color="#d62728", s=65, zorder=5)
    ax.annotate(
        r"Bão hòa $(t = 4{,}0;\ x = 1{,}0)$",
        xy=(bp_e4, xbar_e4),
        xytext=(4.35, 0.72),
        fontsize=9.5,
        fontweight="bold",
        color="#a93226",
        arrowprops=dict(arrowstyle="->", color="#a93226", lw=1.1),
    )

    ax.set_title(
        r"Mô phỏng hàm điều chỉnh trọng số $x^t(e_4)$ theo ngân sách $t$",
        fontsize=11.5,
        fontweight="bold",
    )
    ax.set_xlabel(r"Chi phí / Ngân sách $t$", fontsize=10.5)
    ax.set_ylabel(r"Lượng điều chỉnh $x^t(e_4)$", fontsize=10.5)
    ax.set_xlim(0.0, 7.5)
    ax.set_ylim(-0.08, 1.25)
    ax.grid(True, ls="--", alpha=0.5)
    ax.legend(loc="lower right", fontsize=9.2, frameon=True)

    plt.tight_layout()
    out_path = OUT_DIR / "hinh_2_2_xt.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def plot_fig_2_3():
    """Vẽ và lưu Hình 2.3: Hàm nghịch biến g(t) và các điểm gãy trên Delta(E4, E1)."""
    edges_params = [
        ("e_1", 2.0, 0.5),  # t1 = 1.0
        ("e_2", 2.0, 1.0),  # t2 = 2.0
        ("e_4", 4.0, 1.0),  # t3 = 4.0
        ("e_5", 4.0, 1.5),  # t4 = 6.0
    ]
    delta_val = 3.0

    def calc_g(t_val: float) -> float:
        total_adj = sum(np.minimum(xb, t_val / c) for _, c, xb in edges_params)
        return delta_val - total_adj

    t_vals = np.linspace(0.0, 7.5, 500)
    g_vals = np.array([calc_g(t) for t in t_vals])
    bps = [c * xb for _, c, xb in edges_params]
    g_bps = [calc_g(bp) for bp in bps]
    t_star = 3.0

    fig, ax = plt.subplots(figsize=(8.2, 4.9))
    ax.plot(t_vals, g_vals, color="#6c3483", lw=2.6, label=r"Hàm mục tiêu $g(t)$")
    ax.axhline(0.0, color="#2c3e50", lw=1.3, label=r"Mục tiêu $g(t) = 0$")

    for idx, (bp, g_bp) in enumerate(zip(bps, g_bps), start=1):
        ax.axvline(bp, color="#e74c3c", ls="--", lw=1.1, alpha=0.7)
        ax.scatter([bp], [g_bp], color="#e74c3c", s=55, zorder=5)
        y_off = 0.22 if g_bp >= 0 else -0.35
        ax.text(
            bp + 0.12,
            g_bp + y_off,
            rf"$t_{idx} = {bp:.0f}$",
            color="#c0392b",
            fontsize=9.5,
            fontweight="bold",
        )

    ax.scatter(
        [t_star],
        [0.0],
        color="#1e8449",
        marker="D",
        s=75,
        zorder=6,
        label=r"Nghiệm tối ưu $t^* = 3{,}0 \in (t_2, t_3]$",
    )
    ax.annotate(
        r"Nghiệm $t^* = 3{,}0$ ($g(t^*) = 0$)",
        xy=(t_star, 0.0),
        xytext=(3.15, 1.25),
        fontsize=9.5,
        fontweight="bold",
        color="#1e8449",
        arrowprops=dict(arrowstyle="->", color="#1e8449", lw=1.2),
        bbox=dict(boxstyle="round,pad=0.25", fc="#eafaf1", ec="#1e8449"),
    )

    ax.set_title(
        r"Minh họa hàm giảm nghịch biến $g(t)$ và các điểm gãy ($\Delta(E_4, E_1)$)",
        fontsize=11.5,
        fontweight="bold",
    )
    ax.set_xlabel(r"Chi phí / Ngân sách $t$", fontsize=10.5)
    ax.set_ylabel(r"Độ lệch còn lại $g(t)$", fontsize=10.5)
    ax.set_xlim(0.0, 7.5)
    ax.set_ylim(-1.45, 3.4)
    ax.grid(True, ls="--", alpha=0.5)
    ax.legend(loc="upper right", fontsize=9.0, frameon=True)

    plt.tight_layout()
    out_path = OUT_DIR / "hinh_2_3_gt.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path, bps, g_bps, calc_g(t_star)


def main():
    path_2_2 = plot_fig_2_2()
    path_2_3, bps, g_bps, g_star = plot_fig_2_3()

    print("=== KẾT QUẢ XUẤT BIỂU ĐỒ CHƯƠNG 2 ===")
    print(f"[1] Đã lưu Hình 2.2 tại : {path_2_2}")
    print(f"[2] Đã lưu Hình 2.3 tại : {path_2_3}")
    print("Kiểm chứng giá trị g(t) tại các điểm gãy (Trường hợp 3 - Mục 2.5):")
    for idx, (bp, g_bp) in enumerate(zip(bps, g_bps), start=1):
        print(f"    - t_{idx} = {bp:.1f} -> g(t_{idx}) = {g_bp:+.2f}")
    print(f"    - Tại nghiệm t* = 3.0 -> g(t*) = {g_star:.4f}")


if __name__ == "__main__":
    main()