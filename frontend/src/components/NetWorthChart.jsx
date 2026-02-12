import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

function NetWorthChart({ data }) {
  // Transform data for chart
  const chartData = data.map(point => ({
    date: point.date,
    netWorth: point.net_worth,
    creditScore: point.credit_score
  }));

  return (
    <ResponsiveContainer width="100%" height={400}>
      <LineChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" stroke="#628141" opacity={0.3} />
        <XAxis 
          dataKey="date" 
          stroke="#EBD5AB"
          tick={{ fill: '#EBD5AB' }}
          tickFormatter={(value) => new Date(value).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
        />
        <YAxis 
          yAxisId="left"
          stroke="#8BAE66"
          tick={{ fill: '#EBD5AB' }}
          tickFormatter={(value) => `$${(value / 1000).toFixed(0)}k`}
        />
        <YAxis 
          yAxisId="right"
          orientation="right"
          stroke="#EBD5AB"
          tick={{ fill: '#EBD5AB' }}
        />
        <Tooltip 
          contentStyle={{ 
            backgroundColor: '#1B211A', 
            border: '2px solid #628141',
            borderRadius: '5px',
            color: '#EBD5AB'
          }}
          formatter={(value, name) => {
            if (name === 'Net Worth') {
              return [`$${value.toLocaleString(undefined, { maximumFractionDigits: 2 })}`, name];
            }
            return [value.toFixed(0), name];
          }}
        />
        <Legend 
          wrapperStyle={{ color: '#EBD5AB' }}
        />
        <Line 
          yAxisId="left"
          type="monotone" 
          dataKey="netWorth" 
          stroke="#8BAE66" 
          strokeWidth={3}
          name="Net Worth"
          dot={false}
        />
        <Line 
          yAxisId="right"
          type="monotone" 
          dataKey="creditScore" 
          stroke="#EBD5AB" 
          strokeWidth={2}
          name="Credit Score"
          dot={false}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}

export default NetWorthChart;
