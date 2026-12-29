def find_two_deposits(amounts, transfer):
    # Duyệt một lượt, nhớ số tiền đã gặp và vị trí đầu tiên của nó.
    # Trả ((i, j), số khoản đã xét) hoặc (None, số khoản đã xét).
    seen = {}
    steps = 0
    for j in range(len(amounts)):
        steps += 1
        need = transfer - amounts[j]
        # Tra trước khi ghi để không ghép khoản đang xét với chính nó.
        if need in seen:
            return (seen[need], j), steps
        # Giữ vị trí đầu tiên nếu sổ có nhiều đơn cùng số tiền.
        if amounts[j] not in seen:
            seen[amounts[j]] = j
    return None, steps


def report(amounts, transfer):
    # Dòng đối soát cho kế toán.
    orders, steps = find_two_deposits(amounts, transfer)
    if orders is None:
        return f"Chuyển khoản {transfer}: không khớp hai đơn nào, xét {steps} khoản"
    i, j = orders
    return f"Chuyển khoản {transfer}: đơn {i} và {j} ({amounts[i]} + {amounts[j]}), xét {steps} khoản"


if __name__ == "__main__":
    amounts = [900, 350, 1250, 600, 350, 800]
    for transfer in [1500, 1600, 700, 1800]:
        print(report(amounts, transfer))
    print(report([], 1500))
