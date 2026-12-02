import React, { useCallback, useEffect, useState } from "react";
import { get, post } from "../api.js";

// 现场顺序固定：清台→单插→揭树再插→核树根与拒证→邻口不影响本口
const 流程 = [
  ["①清台", () => post("/api/演示清台"), "已清台"],
  ["②单插口甲", () => post("/api/插", { 口号: "口甲" }), "口甲单插成树，树根一"],
  [
    "③揭树再插",
    async () => {
      // 预期失败闭：败方回包固定文案，原样抛出展示
      await post("/api/插", { 口号: "口甲" });
    },
    "再插落败（同口再插）",
  ],
  ["④核树根与拒证", () => get("/api/枚口核?口号=口甲"), "已核：树根恒一、拒证可按口号回翻"],
  ["⑤邻口口乙贴树", () => post("/api/插", { 口号: "口乙" }), "邻口有树，本口计数不抬高"],
];

const 核列 = ["口号", "树根号", "拒证位", "核对点"];

export default function 总览台() {
  const [ov, setOv] = useState(null);
  const [audit, setAudit] = useState(null);
  const [世代, set世代] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = useCallback(async () => {
    const [o, a, g] = await Promise.all([
      get("/api/总览"),
      get("/api/枚口核"),
      get("/api/清态世代"),
    ]);
    setOv(o);
    setAudit(a);
    set世代(String(g.世代));
  }, []);

  useEffect(() => {
    load().catch((e) => setErr(String(e.message || e)));
  }, [load]);

  async function run(fn, ok) {
    setErr("");
    setMsg("");
    try {
      await fn();
      await load();
      setMsg(ok);
    } catch (e) {
      // 再插落败等回包原文直显，缺字即红，不做本地改写
      setErr(String(e.message || e));
      await load().catch(() => {});
    }
  }

  async function 空闲对拍() {
    setErr("");
    setMsg("");
    try {
      await post("/api/演示清台");
      await post("/api/插", { 口号: "口乙" });
      const a = await get("/api/枚口核?口号=口甲");
      const 行甲 = a.行.find((r) => r.口号 === "口甲");
      if (!行甲 || 行甲.口态 !== "空" || 行甲.树根号 !== 0) {
        throw new Error("对拍破：邻口贴树后口甲非空闲");
      }
      await load();
      setMsg("空闲对拍过：邻口有树，口甲仍空（树根号0）");
    } catch (e) {
      setErr(String(e.message || e));
    }
  }

  return (
    <section>
      <h2 className="块题">总览台</h2>
      <p className="说明">
        同口再插收口：清台→单插→揭树再插→核树根与拒证→邻口不影响本口，按序点完。
        所有水位均取自服务端同票，页面不做本地加减。
      </p>
      <div className="行钮">
        {流程.map(([label, fn, ok]) => (
          <button key={label} type="button" onClick={() => run(fn, ok)}>
            {label}
          </button>
        ))}
        <button className="次" type="button" onClick={空闲对拍}>
          空闲对拍
        </button>
        <button className="次" type="button" onClick={() => load().catch((e) => setErr(String(e.message || e)))}>
          刷新
        </button>
      </div>

      <h3 className="块题">清态写（世代戳）</h3>
      <div className="行钮">
        <input
          aria-label="清态世代"
          value={世代}
          onChange={(e) => set世代(e.target.value)}
          style={{ width: "8rem" }}
        />
        <button
          type="button"
          onClick={() =>
            run(
              () => post("/api/清态写", { 世代: Number(世代) }),
              "清态写成功（世代已推进，同世代再写必败）"
            )
          }
        >
          清态写一次
        </button>
      </div>

      {msg ? <p className="提示">{msg}</p> : null}
      {err ? <p className="提示 错">{err}</p> : null}

      {ov ? (
        <div className="卡格">
          {Object.entries(ov).map(([k, v]) => (
            <div className="卡" key={k}>
              <b>{v}</b>
              <span>{k}</span>
            </div>
          ))}
        </div>
      ) : null}

      <h3 className="块题">核证字段表（只读对拍）</h3>
      <div className="表外">
        <table>
          <thead>
            <tr>
              {核列.map((c) => (
                <th key={c}>{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {(audit?.行 || []).map((r) => (
              <tr key={r.口号}>
                {核列.map((c) => (
                  <td key={c}>{String(r[c] ?? "")}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
