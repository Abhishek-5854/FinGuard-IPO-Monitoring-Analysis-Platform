import React from 'react';

interface GMPChartProps {
  companyName: string;
}

export default function GMPChart({ companyName }: GMPChartProps) {
  // Mock GMP trend data
  const gmpData = [
    { date: '25 Nov', value: 45 },
    { date: '26 Nov', value: 52 },
    { date: '27 Nov', value: 48 },
    { date: '28 Nov', value: 55 },
    { date: '29 Nov', value: 60 },
    { date: '30 Nov', value: 58 },
    { date: '1 Dec', value: 65 }
  ];

  const maxValue = Math.max(...gmpData.map(d => d.value));
  const minValue = Math.min(...gmpData.map(d => d.value));

  return (
    <div style={{
      background: 'white',
      borderRadius: '12px',
      padding: '20px',
      boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
      border: '1px solid #e5e7eb'
    }}>
      <h3 style={{ fontSize: '1.125rem', fontWeight: '600', marginBottom: '16px', color: '#1f2937' }}>
        GMP Trend - {companyName}
      </h3>
      
      <div style={{ display: 'flex', alignItems: 'flex-end', gap: '12px', height: '200px', marginBottom: '12px' }}>
        {gmpData.map((point, index) => {
          const height = ((point.value - minValue) / (maxValue - minValue)) * 160 + 40;
          const isPositive = point.value > gmpData[0].value;
          
          return (
            <div key={index} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px' }}>
              <div style={{
                fontSize: '12px',
                fontWeight: '600',
                color: isPositive ? '#10b981' : '#ef4444'
              }}>
                ₹{point.value}
              </div>
              <div style={{
                width: '100%',
                height: `${height}px`,
                background: isPositive 
                  ? 'linear-gradient(180deg, #10b981 0%, #059669 100%)'
                  : 'linear-gradient(180deg, #ef4444 0%, #dc2626 100%)',
                borderRadius: '8px 8px 0 0',
                transition: 'all 0.3s',
                cursor: 'pointer',
                boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.transform = 'scaleY(1.05)';
                e.currentTarget.style.boxShadow = '0 4px 8px rgba(0,0,0,0.2)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = 'scaleY(1)';
                e.currentTarget.style.boxShadow = '0 2px 4px rgba(0,0,0,0.1)';
              }}
              />
              <div style={{ fontSize: '11px', color: '#6b7280', fontWeight: '500' }}>
                {point.date}
              </div>
            </div>
          );
        })}
      </div>

      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        padding: '12px',
        background: '#f9fafb',
        borderRadius: '8px',
        fontSize: '13px'
      }}>
        <div>
          <span style={{ color: '#6b7280' }}>Current: </span>
          <span style={{ fontWeight: '600', color: '#10b981' }}>₹{gmpData[gmpData.length - 1].value}</span>
        </div>
        <div>
          <span style={{ color: '#6b7280' }}>Change: </span>
          <span style={{ fontWeight: '600', color: '#10b981' }}>
            +{gmpData[gmpData.length - 1].value - gmpData[0].value} ({Math.round(((gmpData[gmpData.length - 1].value - gmpData[0].value) / gmpData[0].value) * 100)}%)
          </span>
        </div>
      </div>
    </div>
  );
}
