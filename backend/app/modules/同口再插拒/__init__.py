"""同口再插拒：同一宿主口同一时刻只许一棵枚举树根。

真相唯一收口（整仓只准贯通一条）：
  第二插的拒证落独立专簿 ``再插拒证``，可按口号过滤；
  宿主口册上不另立拒证位/世代戳，拒绝只以专簿为准，两边不混写。

并发闭：用条件 UPDATE（态='空' 才置有树）抢口号，双线程同口号
只有一行 UPDATE 命中；败方无论读到什么口态，统一落专簿后抛
:class:`再插落败`（错码同口再插，回包固定文案）。
"""
from __future__ import annotations

from app.modules.插脊枚举 import (
    _口,
    新号,
    现在,
    脊异常,
)

# 错码：同口再插
错码 = "同口再插"
# 败方回包固定文案，缺字整笔红
落败文案 = "同口再插落败"

# 本口允许的枚举树根恒为一；树根长度大于一直接红
树根恒数 = 1


class 再插落败(脊异常):
    """第二插被拒（HTTP 400，detail 固定为落败文案）。"""


def 初始化(c) -> None:
    """建专簿与清态世代单例，并给宿主口册补树根键列。"""
    c.executescript(
        """
CREATE TABLE IF NOT EXISTS 再插拒证 (
  拒号 TEXT PRIMARY KEY,
  口号 TEXT NOT NULL,
  流水号 TEXT NOT NULL,
  在树树根键 TEXT NOT NULL DEFAULT '',
  错码 TEXT NOT NULL,
  记时 TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS 索引_拒证_口号 ON 再插拒证(口号);
CREATE TABLE IF NOT EXISTS 清态世代 (
  单例 TEXT PRIMARY KEY CHECK (单例 = '一'),
  世代 INTEGER NOT NULL
);
"""
    )
    cols = {r["name"] for r in c.execute("PRAGMA table_info(宿主口册)").fetchall()}
    if "树根键" not in cols:
        # 胜出树根键：写当前结点号，与枚举树同源；空串表示本口无树根
        c.execute("ALTER TABLE 宿主口册 ADD COLUMN 树根键 TEXT NOT NULL DEFAULT ''")
    row = c.execute("SELECT 世代 FROM 清态世代 WHERE 单例='一'").fetchone()
    if not row:
        c.execute("INSERT INTO 清态世代(单例,世代) VALUES('一',1)")
    c.commit()


def 当前世代(c) -> int:
    row = c.execute("SELECT 世代 FROM 清态世代 WHERE 单例='一'").fetchone()
    return int(row["世代"]) if row else 1


def 重置世代(c) -> None:
    """清台专用：世代回一，保证「写一次后二次写失败」可复现。"""
    c.execute(
        "INSERT INTO 清态世代(单例,世代) VALUES('一',1) "
        "ON CONFLICT(单例) DO UPDATE SET 世代=1"
    )


def _清残留有树(c) -> None:
    """半截插残留：态非空却核不出树根的假有树，拉起即清。

    忙/忙拔口可能处在合法流程中，不动；只回收「有树但无树根」
    与「有树根但描述符行缺失（描述符空）」两类残缺，连同孤儿
    枚举树行一起清掉。
    """
    假有树 = c.execute(
        "SELECT 口号 FROM 宿主口册 WHERE 态='有树' AND 树根键=''"
    ).fetchall()
    for r in 假有树:
        c.execute(
            "UPDATE 宿主口册 SET 态='空', 树根键='', 更新时=? WHERE 口号=?",
            (现在(), r["口号"]),
        )
    孤儿根 = c.execute(
        "SELECT t.结点号, t.口号 FROM 枚举树 t "
        "LEFT JOIN 描述符本 d ON d.结点号=t.结点号 "
        "WHERE t.父结点='' AND d.结点号 IS NULL"
    ).fetchall()
    for r in 孤儿根:
        c.execute("DELETE FROM 枚举树 WHERE 口号=?", (r["口号"],))
        c.execute(
            "UPDATE 宿主口册 SET 态='空', 树根键='', 更新时=? WHERE 口号=?",
            (现在(), r["口号"]),
        )
    # 树根键钉着的结点已不在枚举树：同样是假有树，回收
    失键 = c.execute(
        "SELECT p.口号 FROM 宿主口册 p "
        "LEFT JOIN 枚举树 t ON t.结点号=p.树根键 AND t.父结点='' "
        "WHERE p.树根键!='' AND t.结点号 IS NULL"
    ).fetchall()
    for r in 失键:
        c.execute(
            "UPDATE 宿主口册 SET 态='空', 树根键='', 更新时=? WHERE 口号=?",
            (现在(), r["口号"]),
        )
    c.commit()


def 拒证行(c, 口号: str | None = None) -> list[dict]:
    """拒证专簿，可按口号过滤。"""
    if 口号:
        rows = c.execute(
            "SELECT * FROM 再插拒证 WHERE 口号=? ORDER BY 记时 DESC, 拒号 DESC",
            (口号,),
        ).fetchall()
    else:
        rows = c.execute(
            "SELECT * FROM 再插拒证 ORDER BY 记时 DESC, 拒号 DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def 拒证数(c, 口号: str) -> int:
    return c.execute(
        "SELECT COUNT(*) FROM 再插拒证 WHERE 口号=?", (口号,)
    ).fetchone()[0]


def _落拒证(c, 口号: str, 流水号: str, 在树树根键: str, ts: str) -> str:
    拒号 = 新号("拒")
    c.execute(
        "INSERT INTO 再插拒证(拒号,口号,流水号,在树树根键,错码,记时) "
        "VALUES(?,?,?,?,?,?)",
        (拒号, 口号, 流水号, 在树树根键, 错码, ts),
    )
    return 拒号


def 插(
    c,
    口号: str,
    厂商: str = "Acme",
    产品: str = "外设",
    类码: str = "00",
    配置: str = "cfg0",
    幂等键: str = "",
) -> dict:
    """同口再插收口的插：条件 UPDATE 抢口，败方落专簿。"""
    port = _口(c, 口号)
    if port["冻结"] == "是":
        raise 脊异常("宿主口已冻结")
    _清残留有树(c)

    ts = 现在()
    流水号 = 新号("流水")
    # 原子抢口号：仅当口态为空才置有树。双线程对撞时恰一行命中。
    cur = c.execute(
        "UPDATE 宿主口册 SET 态='有树', 更新时=? "
        "WHERE 口号=? AND 态='空'",
        (ts, 口号),
    )
    if cur.rowcount != 1:
        # 败方：第二插必拒。先读在树树根键作为同源旁证，再落独立专簿。
        在树 = c.execute(
            "SELECT 树根键 FROM 宿主口册 WHERE 口号=?", (口号,)
        ).fetchone()
        在树树根键 = 在树["树根键"] if 在树 else ""
        c.execute(
            "INSERT INTO 插拔流水(流水号,口号,向,结果,记时) VALUES(?,?,?,?,?)",
            (流水号, 口号, "插", "拒", ts),
        )
        _落拒证(c, 口号, 流水号, 在树树根键, ts)
        c.commit()
        raise 再插落败(落败文案)

    # 胜方：长唯一树根，树根键写当前结点号，与枚举树同源同事务。
    结点号 = 新号("结")
    c.execute(
        "INSERT INTO 插拔流水(流水号,口号,向,结果,记时) VALUES(?,?,?,?,?)",
        (流水号, 口号, "插", "成", ts),
    )
    c.execute(
        "INSERT INTO 枚举树(结点号,口号,父结点,层深,类码摘要,名,入树时) "
        "VALUES(?,?,?,?,?,?,?)",
        (结点号, 口号, "", 0, 类码, 产品, ts),
    )
    c.execute(
        "INSERT INTO 描述符本(结点号,厂商,产品,配置摘要,世代,写时) "
        "VALUES(?,?,?,?,?,?)",
        (结点号, 厂商, 产品, 配置, 1, ts),
    )
    c.execute(
        "UPDATE 宿主口册 SET 树根键=? WHERE 口号=?", (结点号, 口号)
    )
    c.commit()
    return {"流水号": 流水号, "结点号": 结点号, "口号": 口号, "态": "有树"}


def 清态写(c, 世代: int) -> dict:
    """带世代戳的清态写：世代对不上即失败，二次清态必败。"""
    if int(世代) != 当前世代(c):
        raise 脊异常("清态世代过期")
    from app.modules import 插脊枚举

    out = 插脊枚举.演示清台(c)
    c.execute("UPDATE 清态世代 SET 世代=世代+1 WHERE 单例='一'")
    c.commit()
    return {"世代": 当前世代(c), "总览": out}


def 枚口核(c, 口号: str | None = None) -> dict:
    """只读核证：口态、树根数、拒证有无、核对点，一次回齐。"""
    if 口号:
        ports = [dict(_口(c, 口号))]
    else:
        ports = [dict(r) for r in c.execute("SELECT * FROM 宿主口册").fetchall()]
    流水核对点 = c.execute("SELECT COUNT(*) FROM 插拔流水").fetchone()[0]
    行 = []
    全过 = True
    for p in ports:
        口号_ = p["口号"]
        树根 = c.execute(
            "SELECT COUNT(*) FROM 枚举树 WHERE 口号=? AND 父结点=''",
            (口号_,),
        ).fetchone()[0]
        钉 = c.execute(
            "SELECT COUNT(*) FROM 接口占位 WHERE 口号=? AND 态='钉'",
            (口号_,),
        ).fetchone()[0]
        拒证 = 拒证数(c, 口号_)
        树根键 = p.get("树根键", "") or ""
        同源根 = c.execute(
            "SELECT 结点号 FROM 枚举树 WHERE 口号=? AND 父结点='' "
            "ORDER BY 入树时 DESC LIMIT 1",
            (口号_,),
        ).fetchone()
        同源根号 = 同源根["结点号"] if 同源根 else ""

        if p["态"] == "忙拔":
            态过 = 钉 > 0
        elif p["态"] == "忙":
            态过 = 树根 > 0 and 钉 > 0
        elif p["态"] == "有树":
            态过 = 树根 > 0 and 钉 == 0
        else:
            态过 = 树根 == 0 and 钉 == 0
        # 树根长度恒一；树根键与枚举树结点号同源；空口树根键必空
        根过 = 树根 <= 树根恒数 and (
            (树根 == 0 and 树根键 == "")
            or (树根 == 1 and 树根键 == 同源根号 and 树根键 != "")
        )
        过 = bool(态过 and 根过)
        if not 过:
            全过 = False
        行.append(
            {
                "口号": 口号_,
                "树根号": 树根,
                "树根键": 树根键,
                "同源根号": 同源根号,
                "拒证位": 拒证,
                "口态": p["态"],
                "钉中": 钉,
                "核对点": 流水核对点,
                "核对": "过" if 过 else "破",
            }
        )
    return {"全过": 全过, "行": 行}
