

from point import Point, INFINITY
from curve_params import ALL_CURVES
from ecdh import generate_keypair, compute_shared_secret, ecdh_exchange


def test_ecdh_protocol():

    print("ТЕСТЫ ПРОТОКОЛА ECDH")


    passed = 0
    total = 0

    for curve in ALL_CURVES:
        total += 1
        try:
            result = ecdh_exchange(curve)

            alice_secret = compute_shared_secret(curve, result['alice_keys'].private_key, result['bob_keys'].public_key)
            bob_secret = compute_shared_secret(curve, result['bob_keys'].private_key, result['alice_keys'].public_key)

            if alice_secret == bob_secret:
                print(f"[PASS] ECDH на кривой p={curve.p.bit_length()} бит: секреты совпадают")
                passed += 1
            else:
                print(f"[FAIL] ECDH на кривой p={curve.p.bit_length()} бит: секреты не совпадают")
        except Exception as e:
            print(f"[FAIL] ECDH на кривой p={curve.p.bit_length()} бит: ошибка {e}")

    print(f"\nИтого: {passed}/{total} тестов прошло")
    return passed, total


def run_all_tests():

    total_passed = 0
    total_tests = 0

    p3, t3 = test_ecdh_protocol()
    total_passed += p3
    total_tests += t3


    print(f"Итог: {total_passed}/{total_tests} тестов прошло")


    if total_passed == total_tests:
        print("Все тесты пройдены успешно")
    else:
        print(f"Провалено тестов: {total_tests - total_passed}")


if __name__ == "__main__":
    run_all_tests()