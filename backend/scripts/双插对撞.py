#!/usr/bin/env python3
"""双插对撞：真双线程抢同一宿主口号。

命名仅属同口再插拒题（双插对撞），不与忙点热拔/半截热拔撕裂共用夹具词。
跑法：
  python -I scripts/双插对撞.py [轮数] [口号]
断言：每轮两个真线程同口号对插，恰一成一败、树根长度恒一、
败方拒证落再插拒证专簿且可按口号过滤。任一处不符即非零退出。
"""
import os
import sys
import tempfile
import threading

# 隔离临时库，避免碰开发库
os.environ.setdefault("数据目录", tempfile.mkdtemp(prefix="jackspine-双插对撞-"))

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import seed  # noqa: E402
from app.db import 连接  # noqa: E402
from app.modules import 同口再插拒, 插脊枚举  # noqa: E402


def 一轮(口号: str) -> dict:
    c = 连接()
    插脊枚举.演示清台(c)
    c.close()

    结局 = []
    线程证 = []
    锁 = threading.Lock()

    def 工() -> None:
        cc = 连接()
        try:
            with 锁:
                线程证.append(threading.get_ident())
            try:
                插脊枚举.插(cc, 口号, 产品="双插对撞棒")
                结局.append("成")
            except 同口再插拒.再插落败:
                结局.append("拒")
        finally:
            cc.close()

    t1 = threading.Thread(target=工, name="双插对撞-甲线")
    t2 = threading.Thread(target=工, name="双插对撞-乙线")
    t1.start()
    t2.start()
    t1.join(timeout=20)
    t2.join(timeout=20)

    # 禁止单线程连调两次冒充双线程
    assert len(线程证) == 2 and len(set(线程证)) == 2, "并非两条真线程"
    assert not t1.is_alive() and not t2.is_alive(), "对撞线程超时未归"

    c = 连接()
    try:
        树根 = c.execute(
            "SELECT COUNT(*) FROM 枚举树 WHERE 口号=? AND 父结点=''", (口号,)
        ).fetchone()[0]
        拒证 = 同口再插拒.拒证行(c, 口号)
        port = c.execute(
            "SELECT 态,树根键 FROM 宿主口册 WHERE 口号=?", (口号,)
        ).fetchone()
    finally:
        c.close()

    assert sorted(结局) == ["成", "拒"], f"结局非一成一败: {结局}"
    assert 树根 == 1, f"树根长度破恒一: {树根}"
    assert len(拒证) == 1, f"拒证专簿应恰一行: {len(拒证)}"
    assert 拒证[0]["错码"] == "同口再插"
    assert 拒证[0]["在树树根键"] == port["树根键"], "拒证钉的在树树根键与口册不同源"
    return {"结局": sorted(结局), "树根": 树根, "拒证": len(拒证), "口态": port["态"]}


def main() -> int:
    轮数 = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    口号 = sys.argv[2] if len(sys.argv) > 2 else "口甲"
    seed.初始化库()
    for i in range(1, 轮数 + 1):
        r = 一轮(口号)
        print(f"[双插对撞] 第{i:02d}轮 口号={口号} -> {r}")
    print(f"[双插对撞] {轮数}轮全过：恰一成一败、树根恒一、拒证可按口号回翻")
    return 0


if __name__ == "__main__":
    sys.exit(main())
