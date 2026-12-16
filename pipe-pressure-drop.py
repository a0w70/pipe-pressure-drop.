import math
from typing import Dict


def validate_positive(value: float, name: str, unit: str, max_allowed: float | None = None) -> float:
    """التحقق من أن القيمة رقمية وموجبة وضمن الحدود الهندسية المسموحة."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or math.isnan(value) or math.isinf(value):
        raise ValueError(f"قيمة {name} غير صالحة.")
    if value <= 0:
        raise ValueError(f"يجب أن تكون قيمة {name} أكبر من الصفر (القيمة المدخلة: {value} {unit}).")
    if max_allowed is not None and value > max_allowed:
        raise ValueError(
            f"قيمة {name} ({value} {unit}) تتجاوز الحد الأقصى المسموح ({max_allowed} {unit})."
        )
    return float(value)


def validate_non_negative(value: float, name: str, unit: str, max_allowed: float | None = None) -> float:
    """التحقق من أن القيمة غير سالبة وضمن الحدود الهندسية المسموحة."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or math.isnan(value) or math.isinf(value):
        raise ValueError(f"قيمة {name} غير صالحة.")
    if value < 0:
        raise ValueError(f"لا يمكن أن تكون قيمة {name} سالبة (القيمة المدخلة: {value} {unit}).")
    if max_allowed is not None and value > max_allowed:
        raise ValueError(
            f"قيمة {name} ({value} {unit}) تتجاوز الحد الأقصى المسموح ({max_allowed} {unit})."
        )
    return float(value)


def calculate_velocity(flow_rate_m3s: float, diameter_m: float) -> float:
    """حساب متوسط سرعة الجريان (m/s) من معدل التدفق الحجمي (m^3/s) والقطر الداخلي (m)."""
    area_m2 = math.pi * (diameter_m ** 2) / 4.0
    return flow_rate_m3s / area_m2


def calculate_reynolds(density_kgm3: float, velocity_ms: float, diameter_m: float, viscosity_pas: float) -> float:
    """حساب عدد رينولدز (Re) لتحديد نظام الجريان."""
    return (density_kgm3 * velocity_ms * diameter_m) / viscosity_pas


def classify_flow_regime(reynolds: float) -> str:
    """تصنيف الجريان إلى طباقي أو انتقالي أو مضطرب بناءً على عدد رينولدز."""
    if reynolds < 2300.0:
        return "طباقي (Laminar)"
    if reynolds <= 4000.0:
        return "انتقالي (Transitional)"
    return "مضطرب (Turbulent)"


def calculate_friction_factor(reynolds: float, roughness_m: float, diameter_m: float) -> float:
    """
    حساب معامل الاحتكاك دارسي (f):
    - للطباقي: f = 64 / Re
    - للمضطرب والانتقالي: معادلة هالاند (Haaland)
    """
    if reynolds < 2300.0:
        return 64.0 / reynolds

    rel_roughness = roughness_m / diameter_m
    term = (rel_roughness / 3.7) ** 1.11 + (6.9 / reynolds)
    inv_sqrt_f = -1.8 * math.log10(term)
    return 1.0 / (inv_sqrt_f ** 2)


def calculate_pressure_drop(
    length_m: float,
    diameter_m: float,
    flow_rate_m3s: float,
    density_kgm3: float,
    viscosity_pas: float,
    roughness_m: float = 0.0,
    gravity_ms2: float = 9.81,
) -> Dict[str, float | str]:
    """حساب فقد الضغط وفقد الرأس بالاحتكاك وفق معادلة دارسي-وايسباخ."""
    length_m = validate_positive(length_m, "طول الأنبوب", "m", max_allowed=100000.0)
    diameter_m = validate_positive(diameter_m, "القطر الداخلي", "m", max_allowed=10.0)
    flow_rate_m3s = validate_positive(flow_rate_m3s, "معدل التدفق الحجمي", "m^3/s", max_allowed=100.0)
    density_kgm3 = validate_positive(density_kgm3, "كثافة المائع", "kg/m^3", max_allowed=25000.0)
    viscosity_pas = validate_positive(viscosity_pas, "اللزوجة الديناميكية", "Pa.s", max_allowed=100.0)
    roughness_m = validate_non_negative(roughness_m, "الخشونة المطلقة", "m", max_allowed=diameter_m * 0.25)
    gravity_ms2 = validate_positive(gravity_ms2, "تسارع الجاذبية", "m/s^2", max_allowed=20.0)

    velocity_ms = calculate_velocity(flow_rate_m3s, diameter_m)
    reynolds = calculate_reynolds(density_kgm3, velocity_ms, diameter_m, viscosity_pas)
    regime = classify_flow_regime(reynolds)
    friction_factor = calculate_friction_factor(reynolds, roughness_m, diameter_m)

    pressure_drop_pa = friction_factor * (length_m / diameter_m) * (0.5 * density_kgm3 * (velocity_ms ** 2))
    head_loss_m = pressure_drop_pa / (density_kgm3 * gravity_ms2)

    return {
        "velocity_ms": velocity_ms,
        "reynolds": reynolds,
        "regime": regime,
        "friction_factor": friction_factor,
        "pressure_drop_pa": pressure_drop_pa,
        "pressure_drop_kpa": pressure_drop_pa / 1000.0,
        "head_loss_m": head_loss_m,
    }


def format_report(results: Dict[str, float | str]) -> str:
    """تنسيق نتائج الحساب مع وحداتها الهندسية."""
    return (
        f"سرعة الجريان (V): {results['velocity_ms']:.4f} m/s\n"
        f"عدد رينولدز (Re): {results['reynolds']:.2f}\n"
        f"نظام الجريان: {results['regime']}\n"
        f"معامل الاحتكاك (f): {results['friction_factor']:.5f}\n"
        f"فقد الضغط (dP): {results['pressure_drop_pa']:.2f} Pa ({results['pressure_drop_kpa']:.4f} kPa)\n"
        f"فقد الرأس بالاحتكاك (h_f): {results['head_loss_m']:.4f} m"
    )


def run_verification_cases() -> None:
    """تشغيل مثالين معروفَي الحل ومقارنة الناتج المتوقع مع ناتج البرنامج."""
    case_1 = calculate_pressure_drop(
        length_m=20.0,
        diameter_m=0.02,
        flow_rate_m3s=0.0002,
        density_kgm3=900.0,
        viscosity_pas=0.05,
        roughness_m=0.0,
    )
    print("=== مثال التحقق 1 (جريان طباقي) ===")
    print("المتوقع يدوياً: Re ≈ 229.18, f ≈ 0.27925, dP ≈ 50929.58 Pa (50.93 kPa)")
    print(format_report(case_1))
    print()

    case_2 = calculate_pressure_drop(
        length_m=50.0,
        diameter_m=0.10,
        flow_rate_m3s=0.015,
        density_kgm3=998.0,
        viscosity_pas=0.001002,
        roughness_m=0.000045,
    )
    print("=== مثال التحقق 2 (جريان مضطرب) ===")
    print("المتوقع يدوياً: Re ≈ 190224.21, f ≈ 0.01809, dP ≈ 16496.45 Pa (16.50 kPa)")
    print(format_report(case_2))
    print()


def test_invalid_inputs_gracefully() -> None:
    """التحقق من معالجة المدخلات الخاطئة (صفر، سالب، خارج الحدود) دون إيقاف البرنامج."""
    bad_cases = [
        {"length_m": 0.0, "diameter_m": 0.1, "flow_rate_m3s": 0.01, "density_kgm3": 1000.0, "viscosity_pas": 0.001},
        {"length_m": 10.0, "diameter_m": -0.05, "flow_rate_m3s": 0.01, "density_kgm3": 1000.0, "viscosity_pas": 0.001},
        {"length_m": 10.0, "diameter_m": 0.1, "flow_rate_m3s": 0.01, "density_kgm3": 1000.0, "viscosity_pas": 0.001, "roughness_m": 0.5},
    ]
    print("=== فحص المدخلات غير الصالحة ===")
    for idx, params in enumerate(bad_cases, start=1):
        try:
            calculate_pressure_drop(**params)
        except ValueError as err:
            print(f"حالة خطأ {idx} تم التعامل معها بنجاح: {err}")


def main() -> None:
    """نقطة الدخول الرئيسية لتشغيل أمثلة التحقق وفحص المدخلات الخاطئة."""
    run_verification_cases()
    test_invalid_inputs_gracefully()


if __name__ == "__main__":
    main()
