import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Home, MapPin, Building2, Ruler, BedDouble, Bath, Clock, Loader2, ArrowRight, Info, AlertTriangle, TrendingUp, TrendingDown } from 'lucide-react';
import PredictionChart from './components/PredictionChart';

const API_BASE = 'http://localhost:5000/api';

function App() {
  const [metadata, setMetadata] = useState(null);
  const [loading, setLoading] = useState(false);
  const [predicting, setPredicting] = useState(false);
  const [result, setResult] = useState(null);
  const [errors, setErrors] = useState({});
  const [formData, setFormData] = useState({
    city: '',
    locality: '',
    property_type: '',
    area_sqft: '',
    bhk: '',
    bath: '',
    property_status: ''
  });

  useEffect(() => {
    const fetchMetadata = async () => {
      setLoading(true);
      try {
        const res = await axios.get(`${API_BASE}/metadata`);
        setMetadata(res.data);
      } catch (err) {
        console.error("Failed to fetch metadata", err);
      } finally {
        setLoading(false);
      }
    };
    fetchMetadata();
  }, []);

  const validate = (data) => {
    const newErrors = {};
    const area = parseFloat(data.area_sqft);
    const bhk = parseInt(data.bhk);
    const bath = parseInt(data.bath);

    if (area) {
      if (area < 300) newErrors.area = "Minimum area is 300 sqft";
      if (area > 10000) newErrors.area = "Maximum area is 10000 sqft";

      if (bhk) {
        const minArea = bhk * 250;
        const maxArea = bhk * 1200;
        if (area < minArea) newErrors.area = `Area too small for ${bhk} BHK (Min: ${minArea} sqft)`;
        if (area > maxArea) newErrors.area = `Area too large for ${bhk} BHK (Max: ${maxArea} sqft)`;
      }
    }

    if (bhk && bath) {
      if (bath > bhk + 2) newErrors.bath = "Too many bathrooms for selected BHK";
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    const updatedData = {
      ...formData,
      [name]: value,
      ...(name === 'city' ? { locality: '' } : {})
    };
    setFormData(updatedData);
    validate(updatedData);
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    if (!validate(formData)) return;

    setPredicting(true);
    setResult(null);
    try {
      const res = await axios.post(`${API_BASE}/predict`, {
        ...formData,
        area_sqft: parseFloat(formData.area_sqft),
        bhk: parseFloat(formData.bhk),
        bath: parseFloat(formData.bath)
      });
      setResult(res.data);
    } catch (err) {
      alert("Prediction failed. Please check inputs.");
    } finally {
      setPredicting(false);
    }
  };

  if (loading || !metadata) {
    return (
      <div className="container" style={{ display: 'flex', justifyContent: 'center', height: '100vh', alignItems: 'center' }}>
        <div className="loader"></div>
      </div>
    );
  }

  const currentLocality = metadata.localities.find(l => l.locality === formData.locality && l.city === formData.city);
  const filteredLocalities = metadata.localities.filter(l => l.city === formData.city);

  return (
    <div className="container">
      <header style={{ textAlign: 'center', marginBottom: '4rem', marginTop: '2rem' }}>
        <h1 style={{ fontSize: '3.5rem', fontWeight: 800, marginBottom: '1rem' }}>
          AI House Price <span style={{ color: '#3b82f6' }}>Predictor</span>
        </h1>
        <p style={{ color: '#94a3b8', fontSize: '1.2rem' }}>
          Real Estate Intelligence with XGBoost Constraints.
        </p>
      </header>

      <div className="grid-cols-2" style={{ alignItems: 'start' }}>
        {/* Input Form */}
        <section className="glass-card">
          <h2 style={{ marginBottom: '2rem', display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <Building2 size={24} color="#3b82f6" /> Property Constraints
          </h2>
          <form onSubmit={handlePredict}>
            <div className="grid-cols-2">
              <div className="input-group">
                <label><MapPin size={14} style={{ marginRight: '4px' }} /> City</label>
                <select name="city" value={formData.city} onChange={handleChange} required>
                  <option value="">Select City</option>
                  {metadata.cities.map(c => <option key={c} value={c}>{c.replace(/_/g, ' ')}</option>)}
                </select>
              </div>
              <div className="input-group">
                <label><Home size={14} style={{ marginRight: '4px' }} /> Locality</label>
                <select name="locality" value={formData.locality} onChange={handleChange} required disabled={!formData.city}>
                  <option value="">Select Locality</option>
                  {filteredLocalities.map(l => <option key={l.locality} value={l.locality}>{l.locality.replace(/_/g, ' ')}</option>)}
                </select>
              </div>
            </div>

            <div className="input-group">
              <label><Building2 size={14} style={{ marginRight: '4px' }} /> Property Type</label>
              <select name="property_type" value={formData.property_type} onChange={handleChange} required>
                <option value="">Select Type</option>
                <option value="apartment">Apartment</option>
                <option value="villa">Villa</option>
                <option value="independent_house">Independent House</option>
              </select>
            </div>

            <div className="grid-cols-2">
              <div className="input-group">
                <label><BedDouble size={14} style={{ marginRight: '4px' }} /> BHK</label>
                <select name="bhk" value={formData.bhk} onChange={handleChange} required>
                  <option value="">Dropdown</option>
                  {[1, 2, 3, 4, 5, 6].map(n => <option key={n} value={n}>{n} BHK</option>)}
                </select>
              </div>
              <div className="input-group">
                <label><Bath size={14} style={{ marginRight: '4px' }} /> Bathrooms</label>
                <select name="bath" value={formData.bath} onChange={handleChange} required>
                  <option value="">Dropdown</option>
                  {[1, 2, 3, 4, 5, 6].map(n => <option key={n} value={n}>{n} Baths</option>)}
                </select>
              </div>
            </div>

            <div className="input-group">
              <label><Ruler size={14} style={{ marginRight: '4px' }} /> Area (Sq.Ft)</label>
              <input type="number" name="area_sqft" value={formData.area_sqft} onChange={handleChange} placeholder="e.g. 1500" required />
              {errors.area && <p style={{ color: '#ef4444', fontSize: '0.8rem', marginTop: '0.4rem' }}>{errors.area}</p>}
              {formData.bhk && !errors.area && (
                <p style={{ color: '#68748b', fontSize: '0.75rem', marginTop: '0.4rem' }}>
                  Recommended: {parseInt(formData.bhk) * 250} - {parseInt(formData.bhk) * 1200} sqft
                </p>
              )}
            </div>

            <div className="grid-cols-2">
              <div className="input-group">
                <label><Clock size={14} style={{ marginRight: '4px' }} /> Status</label>
                <select name="property_status" value={formData.property_status} onChange={handleChange} required>
                  <option value="">Select</option>
                  <option value="ready_to_move">Ready to Move</option>
                  <option value="under_construction">Under Construction</option>
                </select>
              </div>
            </div>

            {errors.bath && <p style={{ color: '#ef4444', fontSize: '0.8rem', marginBottom: '1rem' }}><AlertTriangle size={12} /> {errors.bath}</p>}

            {currentLocality && (
              <div style={{ background: 'rgba(59, 130, 246, 0.1)', padding: '1rem', borderRadius: '0.75rem', marginBottom: '1.5rem', border: '1px solid rgba(59, 130, 246, 0.2)' }}>
                <h4 style={{ fontSize: '0.9rem', color: '#60a5fa', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <Info size={16} /> Locality Insight
                </h4>
                <p style={{ fontSize: '0.85rem', marginTop: '0.5rem', opacity: 0.9 }}>
                  Properties in <strong>{formData.locality.replace(/_/g, ' ')}</strong> have an average price of <strong>₹{currentLocality.locality_avg_price.toLocaleString()}</strong> per sqft.
                </p>
              </div>
            )}

            <button type="submit" className="btn-predict" disabled={predicting || Object.keys(errors).length > 0}>
              {predicting ? <Loader2 className="rotation" /> : 'Predict Property Price'}
            </button>
          </form>
        </section>

        {/* Prediction Results */}
        <section>
          {result ? (
            <div className="result-card glass-card" style={{ background: 'rgba(30, 41, 59, 0.9)', border: '1px solid #3b82f6' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h3 style={{ color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.05em', fontSize: '0.9rem' }}>
                  {formData.property_type.replace(/_/g, ' ')} Valuation
                </h3>
                {formData.property_type === 'villa' && (
                  <span className="badge" style={{ background: 'rgba(251, 191, 36, 0.2)', color: '#fbbf24', marginLeft: 'auto', marginRight: '1rem' }}>Villa Premium</span>
                )}
                {formData.property_type === 'independent_house' && (
                  <span className="badge" style={{ background: 'rgba(251, 191, 36, 0.2)', color: '#fbbf24', marginLeft: 'auto', marginRight: '1rem' }}>House Premium</span>
                )}
                {Math.abs((result.estimated_price_per_sqft / result.locality_average_price - 1) * 100) < 1 ? (
                  <span className="badge" style={{ background: 'rgba(59, 130, 246, 0.2)', color: '#60a5fa' }}>Fair Market Value</span>
                ) : result.estimated_price_per_sqft > result.locality_average_price ? (
                  <span className="badge badge-expensive">
                    <TrendingUp size={12} /> {Math.round((result.estimated_price_per_sqft / result.locality_average_price - 1) * 100)}% Above Average
                  </span>
                ) : (
                  <span className="badge badge-cheap">
                    <TrendingDown size={12} /> {Math.round((1 - result.estimated_price_per_sqft / result.locality_average_price) * 100)}% Below Average
                  </span>
                )}
              </div>
              <div className="price-display">
                {result.predicted_price_display}
              </div>

              <div style={{ display: 'flex', gap: '1rem', marginBottom: '2rem', color: '#94a3b8' }}>
                <span>₹{result.estimated_price_per_sqft.toLocaleString()} / sqft</span>
                <span>•</span>
                <span>{formData.area_sqft} Sq.Ft</span>
              </div>

              <div style={{ borderTop: '1px solid var(--glass-border)', paddingTop: '2rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.75rem' }}>
                  <span style={{ color: '#94a3b8' }}>Neighborhood Average:</span>
                  <span>₹{result.locality_average_price.toLocaleString()} / sqft</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.75rem' }}>
                  <span style={{ color: '#94a3b8' }}>Spaciousness Index:</span>
                  <span style={{ color: (formData.area_sqft / formData.bhk) > 600 ? '#10b981' : '#94a3b8' }}>
                    {Math.round(formData.area_sqft / formData.bhk)} sqft / BHK
                  </span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: '#94a3b8' }}>Layout Efficiency:</span>
                  <span>{Math.round((formData.bhk / formData.bath) * 10) / 10} BHK/Bath Ratio</span>
                </div>
              </div>

              <PredictionChart
                predictedPrice={result.predicted_price}
                localityAverage={result.locality_average_price * formData.area_sqft}
                marketRange={{
                  min: result.market_range.min * formData.area_sqft,
                  max: result.market_range.max * formData.area_sqft
                }}
              />
            </div>
          ) : (
            <div className="glass-card" style={{ height: '100%', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', textAlign: 'center', color: '#64748b', minHeight: '400px' }}>
              <Building2 size={64} style={{ marginBottom: '1.5rem', opacity: 0.15 }} />
              <h3 style={{ fontWeight: 600 }}>Property Valuation Engine</h3>
              <p style={{ maxWidth: '300px', fontSize: '0.9rem', color: '#94a3b8', marginTop: '0.5rem' }}>
                Fill in the property constraints to launch the AI analysis.
              </p>
            </div>
          )}
        </section>
      </div>

      <footer style={{ marginTop: '5rem', textAlign: 'center', color: '#475569', paddingBottom: '3rem' }}>
        &copy; 2026 AI Real Estate Analytics Platform. Optimized XGBoost Engine.
      </footer>
    </div>
  );
}

export default App;
