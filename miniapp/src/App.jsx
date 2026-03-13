import { useEffect, useMemo, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api'

function formatMoney(value) {
  return new Intl.NumberFormat('en-US').format(value || 0)
}

function getTelegramUserId() {
  const tg = window.Telegram?.WebApp
  const fromTg = tg?.initDataUnsafe?.user?.id
  if (fromTg) return fromTg

  const params = new URLSearchParams(window.location.search)
  const fromQuery = params.get('telegram_user_id')
  return fromQuery ? Number(fromQuery) : 1
}

export default function App() {
  const [overview, setOverview] = useState({ expense: 0, income: 0, net: 0 })
  const [categories, setCategories] = useState([])
  const [recent, setRecent] = useState([])
  const telegramUserId = useMemo(getTelegramUserId, [])

  useEffect(() => {
    const load = async () => {
      const [oRes, cRes, rRes] = await Promise.all([
        fetch(`${API_BASE}/dashboard/overview?telegram_user_id=${telegramUserId}`),
        fetch(`${API_BASE}/dashboard/categories?telegram_user_id=${telegramUserId}`),
        fetch(`${API_BASE}/transactions/recent?telegram_user_id=${telegramUserId}`),
      ])
      const [oData, cData, rData] = await Promise.all([oRes.json(), cRes.json(), rRes.json()])
      setOverview(oData)
      setCategories(cData)
      setRecent(rData)
    }

    load().catch(console.error)
  }, [telegramUserId])

  return (
    <div className="container">
      <h2>Finance Dashboard</h2>
      <div className="grid">
        <div className="card">
          <div className="title">Monthly Expense</div>
          <div className="value">{formatMoney(overview.expense)} UZS</div>
        </div>
        <div className="card">
          <div className="title">Monthly Income</div>
          <div className="value">{formatMoney(overview.income)} UZS</div>
        </div>
        <div className="card">
          <div className="title">Net</div>
          <div className="value">{formatMoney(overview.net)} UZS</div>
        </div>
      </div>

      <div className="section card">
        <div className="title">Spending by Category</div>
        <div style={{ width: '100%', height: 280 }}>
          <ResponsiveContainer>
            <BarChart data={categories}>
              <XAxis dataKey="category" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="amount" fill="#2563eb" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="section card">
        <div className="title">Recent Transactions</div>
        <table className="table">
          <thead>
            <tr>
              <th>Type</th>
              <th>Amount</th>
              <th>Currency</th>
              <th>Note</th>
            </tr>
          </thead>
          <tbody>
            {recent.map((tx) => (
              <tr key={tx.id}>
                <td>{tx.type}</td>
                <td>{formatMoney(tx.amount)}</td>
                <td>{tx.currency}</td>
                <td>{tx.note || '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
