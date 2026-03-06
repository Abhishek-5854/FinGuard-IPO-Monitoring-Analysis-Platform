import { FileDown, TrendingUp, TrendingDown, AlertCircle, CheckCircle2 } from 'lucide-react';

interface AuditPanelProps {
  companyName: string;
}

const auditData: Record<string, any> = {
  'TechVision Ltd.': {
    riskScore: 6.5,
    gainPotential: 'High',
    confidence: 87,
    summary: 'Strong fundamentals with consistent revenue growth of 45% YoY. The company has secured strategic partnerships and demonstrates solid market positioning in the SaaS sector.',
    pros: [
      'Robust revenue growth trajectory',
      'Strong client retention rate (94%)',
      'Experienced management team',
      'Low debt-to-equity ratio (0.3)',
    ],
    cons: [
      'Limited geographic diversification',
      'High valuation compared to peers',
      'Dependency on top 3 clients (35%)',
    ],
  },
  'GreenEnergy Corp.': {
    riskScore: 5.2,
    gainPotential: 'Medium-High',
    confidence: 82,
    summary: 'Renewable energy sector leader with government policy tailwinds. Consistent order book and established operational track record across multiple projects.',
    pros: [
      'Government incentives alignment',
      'Strong order book visibility',
      'Asset-light business model',
      'ESG-focused portfolio',
    ],
    cons: [
      'Policy dependency risks',
      'Intense competition in sector',
      'Working capital intensive',
    ],
  },
  'HealthPlus Pharma': {
    riskScore: 7.2,
    gainPotential: 'Medium',
    confidence: 75,
    summary: 'Pharmaceutical company with diverse product portfolio but facing regulatory headwinds. Strong R&D pipeline but higher than average sector risk.',
    pros: [
      'Diverse product range',
      'Strong R&D investments',
      'Export market presence',
      'USFDA approved facilities',
    ],
    cons: [
      'Regulatory compliance issues pending',
      'High working capital requirements',
      'Patent expiration risks',
      'Price control regulations impact',
    ],
  },
  'FinTech Solutions': {
    riskScore: 8.1,
    gainPotential: 'Low',
    confidence: 68,
    summary: 'Digital payments player in competitive market. Recent losses and customer acquisition costs remain elevated. Market saturation concerns persist.',
    pros: [
      'Growing digital payments market',
      'Strategic investor backing',
      'Technology platform scalability',
    ],
    cons: [
      'Continuous losses for 3 years',
      'High customer acquisition costs',
      'Intense competitive landscape',
      'Regulatory uncertainty',
    ],
  },
  'AutoDrive Systems': {
    riskScore: 6.8,
    gainPotential: 'High',
    confidence: 80,
    summary: 'Automotive component manufacturer with exposure to EV transition. Solid operational metrics but cyclical industry exposure.',
    pros: [
      'EV component portfolio',
      'Tier-1 auto OEM partnerships',
      'Export revenue (42%)',
      'Backward integration benefits',
    ],
    cons: [
      'Cyclical industry exposure',
      'Raw material price volatility',
      'Dependent on auto sector growth',
    ],
  },
  'SmartHome Tech': {
    riskScore: 5.8,
    gainPotential: 'Medium-High',
    confidence: 78,
    summary: 'IoT-enabled home automation solutions provider targeting premium segment. Niche positioning with strong margin profile.',
    pros: [
      'High margin business (22% EBITDA)',
      'Premium brand positioning',
      'Patent portfolio protection',
      'Subscription revenue model',
    ],
    cons: [
      'Limited market size currently',
      'Price-sensitive market segment',
      'Technology obsolescence risk',
    ],
  },
};

export function AuditPanel({ companyName }: AuditPanelProps) {
  const audit = auditData[companyName] || auditData['TechVision Ltd.'];

  const getRiskColor = (score: number) => {
    if (score <= 5) return 'text-green-600';
    if (score <= 7) return 'text-yellow-600';
    return 'text-red-600';
  };

  const handleExport = (format: string) => {
    // Mock export functionality
    alert(`Exporting audit report as ${format}...`);
  };

  return (
    <div className="bg-white rounded-lg border border-gray-200 shadow-sm">
      {/* Header */}
      <div className="px-6 py-4 border-b border-gray-200 bg-gradient-to-r from-[#1e3a5f] to-[#2d4f73]">
        <div className="flex items-center gap-2 text-white">
          <AlertCircle size={20} />
          <span>AI Audit Summary</span>
        </div>
        <p className="text-sm text-blue-200 mt-1">{companyName}</p>
      </div>

      {/* Risk Metrics */}
      <div className="p-6 border-b border-gray-200">
        <div className="grid grid-cols-3 gap-4">
          <div className="text-center">
            <p className="text-xs text-gray-500 mb-1">Risk Score</p>
            <p className={`${getRiskColor(audit.riskScore)}`}>
              {audit.riskScore}/10
            </p>
          </div>
          <div className="text-center">
            <p className="text-xs text-gray-500 mb-1">Gain Potential</p>
            <p className="text-gray-900">{audit.gainPotential}</p>
          </div>
          <div className="text-center">
            <p className="text-xs text-gray-500 mb-1">Confidence</p>
            <p className="text-gray-900">{audit.confidence}%</p>
          </div>
        </div>
      </div>

      {/* Summary */}
      <div className="p-6 border-b border-gray-200 bg-blue-50">
        <div className="flex items-start gap-2">
          <AlertCircle size={16} className="text-blue-600 mt-1 flex-shrink-0" />
          <p className="text-sm text-gray-700 leading-relaxed">{audit.summary}</p>
        </div>
      </div>

      {/* Pros & Cons */}
      <div className="p-6 space-y-4">
        {/* Pros */}
        <div className="bg-green-50 rounded-lg p-4 border border-green-200">
          <div className="flex items-center gap-2 mb-3">
            <TrendingUp size={18} className="text-green-700" />
            <span className="text-sm text-green-900">Pros</span>
          </div>
          <ul className="space-y-2">
            {audit.pros.map((pro: string, index: number) => (
              <li key={index} className="flex items-start gap-2 text-sm text-gray-700">
                <CheckCircle2 size={16} className="text-green-600 mt-0.5 flex-shrink-0" />
                <span>{pro}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Cons */}
        <div className="bg-red-50 rounded-lg p-4 border border-red-200">
          <div className="flex items-center gap-2 mb-3">
            <TrendingDown size={18} className="text-red-700" />
            <span className="text-sm text-red-900">Cons</span>
          </div>
          <ul className="space-y-2">
            {audit.cons.map((con: string, index: number) => (
              <li key={index} className="flex items-start gap-2 text-sm text-gray-700">
                <AlertCircle size={16} className="text-red-600 mt-0.5 flex-shrink-0" />
                <span>{con}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Export Buttons */}
      <div className="px-6 py-4 bg-gray-50 border-t border-gray-200 flex gap-3">
        <button
          onClick={() => handleExport('PDF')}
          className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-[#1e3a5f] text-white rounded-lg hover:bg-[#2d4f73] transition-colors"
        >
          <FileDown size={16} />
          <span className="text-sm">Export PDF</span>
        </button>
        <button
          onClick={() => handleExport('Excel')}
          className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
        >
          <FileDown size={16} />
          <span className="text-sm">Export Excel</span>
        </button>
      </div>
    </div>
  );
}
