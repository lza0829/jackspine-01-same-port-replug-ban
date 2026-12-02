"""同口再插拒验收测试。

夹具命名只在同口第二插域内（同口再插 / 再插拒证 / 双插对撞），
不与忙点热拔、半截热拔撕裂等邻题共用夹具词。
"""
import json
import os
import tempfile
import threading
from pathlib import Path

import pytest

_tmpdir = tempfile.mkdtemp(prefix="jackspine-replug-")
os.environ["数据目录"] = _tmpdir

from fastapi.testclient import TestClient  # noqa: E402

from app import seed  # noqa: E402
from app.db import 连接  # noqa: E402
from app.main import app  # noqa: E402
from app.modules import 同口再插拒, 插脊枚举  # noqa: E402

夹具目录 = Path(__file__).resolve().parent.parent.parent / "fixtures" / "同口再插拒"


@pytest.fixture(autouse=True)
def _fresh():
    db = Path(_tmpdir) / "插脊.db"
    if db.exists():
        db.unlink()
    seed.初始化库()
    yield


def _树根数(口号="口甲"):
    c = 连接()
    try:
        return c.execute(
            "SELECT COUNT(*) FROM 枚举树 WHERE 口号=? AND 父结点=''", (口号,)
        ).fetchone()[0]
    finally:
        c.close()


# 袋一：空口单插成树袋
def test_空口单插见树根一():
    c = 连接()
    插脊枚举.演示清台(c)
    out = 插脊枚举.插(c, "口甲", 产品="空口单插棒")
    assert _树根数() == 1
    port = c.execute("SELECT * FROM 宿主口册 WHERE 口号='口甲'").fetchone()
    # 胜出树根键写当前结点号且与枚举树同源
    assert port["树根键"] == out["结点号"]
    同源 = c.execute(
        "SELECT 结点号 FROM 枚举树 WHERE 口号='口甲' AND 父结点=''"
    ).fetchone()
    assert port["树根键"] == 同源["结点号"]
    c.close()


# 袋二：揭树后再插袋
def test_揭树后再插落拒证且树根仍一():
    c = 连接()
    插脊枚举.演示清台(c)
    插脊枚举.插(c, "口甲", 产品="首插")
    with pytest.raises(同口再插拒.再插落败, match=同口再插拒.落败文案):
        插脊枚举.插(c, "口甲", 产品="第二插")
    # 树根长度恒一，大于一直接红
    assert _树根数() == 1
    拒 = 同口再插拒.拒证行(c, "口甲")
    assert len(拒) == 1
    assert 拒[0]["错码"] == "同口再插"
    assert 拒[0]["口号"] == "口甲"
    c.close()


def test_拒证可按口号过滤且邻口不串():
    c = 连接()
    插脊枚举.演示清台(c)
    插脊枚举.插(c, "口甲")
    with pytest.raises(同口再插拒.再插落败):
        插脊枚举.插(c, "口甲")
    with pytest.raises(同口再插拒.再插落败):
        插脊枚举.插(c, "口甲")
    # 邻口有树不得抬高本口空闲计数：口乙单插成树
    插脊枚举.插(c, "口乙")
    assert len(同口再插拒.拒证行(c, "口甲")) == 2
    assert 同口再插拒.拒证行(c, "口乙") == []
    assert len(同口再插拒.拒证行(c)) == 2
    # 邻口有树，本口仍可核出口乙自己的树根一
    assert _树根数("口乙") == 1
    assert _树根数("口甲") == 1
    c.close()


def test_双线程抢同口号恰一成一败():
    """真双线程对撞：禁单线程连调两次冒充。"""
    c = 连接()
    插脊枚举.演示清台(c)
    c.close()
    结果 = []

    def 工():
        cc = 连接()
        try:
            try:
                插脊枚举.插(cc, "口甲", 产品="对撞棒")
                结果.append("成")
            except 同口再插拒.再插落败:
                结果.append("拒")
        finally:
            cc.close()

    t1 = threading.Thread(target=工)
    t2 = threading.Thread(target=工)
    t1.start()
    t2.start()
    t1.join(timeout=15)
    t2.join(timeout=15)
    assert sorted(结果) == ["成", "拒"]
    assert _树根数() == 1
    c = 连接()
    拒 = 同口再插拒.拒证行(c, "口甲")
    assert len(拒) == 1
    # 拒证钉住的在树树根键就是胜出树根
    port = c.execute("SELECT 树根键 FROM 宿主口册 WHERE 口号='口甲'").fetchone()
    assert 拒[0]["在树树根键"] == port["树根键"]
    c.close()


def test_连点两次不是双线程也必拒():
    """页面连点两次（同连接顺序调用）不得顶替真双线程，第二插仍拒。"""
    c = 连接()
    插脊枚举.演示清台(c)
    插脊枚举.插(c, "口甲")
    with pytest.raises(同口再插拒.再插落败):
        插脊枚举.插(c, "口甲")
    assert _树根数() == 1
    c.close()


def test_半截插残留的有树绿拉起清掉():
    """描述符行空（揭掉树上证据）的残缺，拉起即清，再插可成树。"""
    c = 连接()
    插脊枚举.演示清台(c)
    out = 插脊枚举.插(c, "口甲")
    # 模拟半截：描述符本行被掐，口态仍挂有树绿
    c.execute("DELETE FROM 描述符本 WHERE 结点号=?", (out["结点号"],))
    c.commit()
    c.close()
    # 重新拉起：残留回收
    seed.初始化库()
    c = 连接()
    port = c.execute("SELECT 态,树根键 FROM 宿主口册 WHERE 口号='口甲'").fetchone()
    assert port["态"] == "空"
    assert port["树根键"] == ""
    # 清后再插：树根数仍为一
    插脊枚举.插(c, "口甲")
    assert _树根数() == 1
    c.close()


def test_断树根键的假有树拉起清掉():
    """树根键钉着的枚举树根已消失：拉起即清，禁假有树。"""
    c = 连接()
    插脊枚举.演示清台(c)
    插脊枚举.插(c, "口甲")
    c.execute("DELETE FROM 枚举树 WHERE 口号='口甲'")
    c.commit()
    c.close()
    seed.初始化库()
    c = 连接()
    port = c.execute("SELECT 态,树根键 FROM 宿主口册 WHERE 口号='口甲'").fetchone()
    assert port["态"] == "空" and port["树根键"] == ""
    插脊枚举.插(c, "口甲")
    assert _树根数() == 1
    c.close()


def test_清态写一次成功二次失败():
    c = 连接()
    插脊枚举.演示清台(c)
    g = 同口再插拒.当前世代(c)
    同口再插拒.清态写(c, g)
    with pytest.raises(插脊枚举.脊异常, match="清态世代过期"):
        同口再插拒.清态写(c, g)
    c.close()


def test_刷新后败方空手禁缓存第二树():
    """败方回包不含第二树根；重开连接复核仍只有一棵树。"""
    c = 连接()
    插脊枚举.演示清台(c)
    首 = 插脊枚举.插(c, "口甲")
    with pytest.raises(同口再插拒.再插落败):
        插脊枚举.插(c, "口甲")
    c.close()
    c2 = 连接()
    roots = [
        dict(r)
        for r in c2.execute(
            "SELECT * FROM 枚举树 WHERE 口号='口甲' AND 父结点=''"
        ).fetchall()
    ]
    assert len(roots) == 1
    assert roots[0]["结点号"] == 首["结点号"]
    port = c2.execute("SELECT * FROM 宿主口册 WHERE 口号='口甲'").fetchone()
    assert port["树根键"] == 首["结点号"]
    c2.close()


def test_邻口有树不影响口甲空闲计数():
    c = 连接()
    插脊枚举.演示清台(c)
    插脊枚举.插(c, "口乙")  # 邻口树贴来
    audit = 插脊枚举.枚口核(c, "口甲")
    行甲 = next(r for r in audit["行"] if r["口号"] == "口甲")
    assert 行甲["口态"] == "空"
    assert 行甲["树根号"] == 0
    assert 行甲["核对"] == "过"
    c.close()


def test_核证字段表四列可对拍():
    c = 连接()
    插脊枚举.演示清台(c)
    插脊枚举.插(c, "口甲")
    with pytest.raises(同口再插拒.再插落败):
        插脊枚举.插(c, "口甲")
    audit = 插脊枚举.枚口核(c, "口甲")
    行 = audit["行"][0]
    for col in ("口号", "树根号", "拒证位", "核对点"):
        assert col in 行
    assert 行["口号"] == "口甲"
    assert 行["树根号"] == 1
    assert 行["拒证位"] == 1
    assert isinstance(行["核对点"], int) and 行["核对点"] >= 1
    c.close()


def test_http_败方回包固定文案():
    with TestClient(app) as cli:
        cli.post("/api/演示清台")
        r1 = cli.post("/api/插", json={"口号": "口甲"})
        assert r1.status_code == 200
        r2 = cli.post("/api/插", json={"口号": "口甲"})
        assert r2.status_code == 400
        assert r2.json()["detail"] == 同口再插拒.落败文案
        # 拒证可按口号回翻
        r3 = cli.get("/api/再插拒证", params={"口号": "口甲"})
        assert r3.status_code == 200
        rows = r3.json()
        assert len(rows) == 1 and rows[0]["错码"] == "同口再插"


def test_两袋料落盘且断言树根恒一():
    for 名 in ("空口单插成树袋.json", "揭树后再插袋.json"):
        data = json.loads((夹具目录 / 名).read_text(encoding="utf-8"))
        assert data["树根恒数"] == 1
        assert data["真相"] == "独立插拔拒行专簿"
