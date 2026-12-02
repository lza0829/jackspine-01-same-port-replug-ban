import React, { useCallback, useEffect, useState } from "react";
import { get } from "../api.js";

export default function 宿主口() {
  const [ports, setPorts] = useState([]);
  const [audit, setAudit] = useState({ 行: [] });
  const [err, setErr] = useState("");

  const load = useCallback(async () => {
    setErr("");
    try {
      const [p, a] = await Promise.all([get("/api/宿主口"), get("/api/枚口核")]);
      setPorts(p);
      setAudit(a);
    } catch (e) {
      setErr(String(e.message || e));
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  // 树根水位只取枚口核，口册只出口态；按口号对拍，页面不做本地加减
  const 核行 = new Map((audit.行 || []).map((r) => [r.口号, r]));

  return (
    <section>
      <h2 className="块题">宿主口</h2>
      <p className="说明">
        口态徽章取自宿主口册，树根水位取自枚口核，二者同源对拍；邻口有树不抬高本口水位。
      </p>
      <div className="行钮">
        <button className="次" type="button" onClick={load}>
          刷新
        </button>
      </div>
      {err ? <p className="提示 错">{err}</p> : null}
      <div className="表外">
        <table>
          <thead>
            <tr>
              <th>口号</th>
              <th>名</th>
              <th>口态徽章</th>
              <th>树根水位</th>
              <th>树根键</th>
              <th>核对</th>
            </tr>
          </thead>
          <tbody>
            {ports.length === 0 ? (
              <tr>
                <td colSpan={6}>暂无口</td>
              </tr>
            ) : (
              ports.map((p) => {
                const 核 = 核行.get(p.口号) || {};
                return (
                  <tr key={p.口号}>
                    <td>{p.口号}</td>
                    <td>{p.名}</td>
                    <td>
                      <span className={p.态 === "空" ? "徽通" : "徽破"}>{p.态}</span>
                    </td>
                    <td>{String(核.树根号 ?? 0)}</td>
                    <td>{p.树根键 || "—"}</td>
                    <td>
                      <span className={核.核对 === "过" ? "徽通" : "徽破"}>
                        {核.核对 || "—"}
                      </span>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
