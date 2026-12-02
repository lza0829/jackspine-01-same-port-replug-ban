import React, { useCallback, useEffect, useState } from "react";
import { get } from "../api.js";

const 口号项 = ["", "口甲", "口乙", "口丙"];

export default function 再插拒证() {
  const [rows, setRows] = useState([]);
  const [口号, set口号] = useState("");
  const [err, setErr] = useState("");

  const load = useCallback(async () => {
    setErr("");
    try {
      const q = 口号 ? `?口号=${encodeURIComponent(口号)}` : "";
      setRows(await get(`/api/再插拒证${q}`));
    } catch (e) {
      setErr(String(e.message || e));
    }
  }, [口号]);

  useEffect(() => {
    load();
  }, [load]);

  const cols = rows[0] ? Object.keys(rows[0]) : [];

  return (
    <section>
      <h2 className="块题">再插拒证专簿</h2>
      <p className="说明">
        同口第二插的唯一真相落本专簿，可按口号过滤；宿主口册不另立拒证位，两边不混写。
      </p>
      <div className="行钮">
        <label>
          口号过滤：
          <select value={口号} onChange={(e) => set口号(e.target.value)}>
            {口号项.map((k) => (
              <option key={k || "全"} value={k}>
                {k || "全部口"}
              </option>
            ))}
          </select>
        </label>
        <button className="次" type="button" onClick={load}>
          回翻拒证
        </button>
      </div>
      {err ? <p className="提示 错">{err}</p> : null}
      <div className="表外">
        <table>
          <thead>
            <tr>
              {cols.map((c) => (
                <th key={c}>{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 ? (
              <tr>
                <td colSpan={cols.length || 1}>暂无拒证行</td>
              </tr>
            ) : (
              rows.map((r) => (
                <tr key={r.拒号}>
                  {cols.map((c) => (
                    <td key={c}>
                      {c === "错码" ? (
                        <span className="徽破">{r[c]}</span>
                      ) : (
                        String(r[c] ?? "")
                      )}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
