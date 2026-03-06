import React from 'react';
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    BarElement,
    Title,
    Tooltip,
    Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';

ChartJS.register(
    CategoryScale,
    LinearScale,
    BarElement,
    Title,
    Tooltip,
    Legend
);

const PredictionChart = ({ predictedPrice, localityAverage, marketRange }) => {
    const options = {
        indexAxis: 'y',
        elements: {
            bar: {
                borderWidth: 2,
            },
        },
        responsive: true,
        plugins: {
            legend: {
                display: false,
            },
            title: {
                display: true,
                text: 'Price Comparison (₹)',
                color: '#f8fafc',
                font: { size: 16 }
            },
            tooltip: {
                callbacks: {
                    label: (context) => {
                        return ` ₹${context.raw.toLocaleString()}`;
                    }
                }
            }
        },
        scales: {
            x: {
                grid: { color: 'rgba(255, 255, 255, 0.1)' },
                ticks: { color: '#94a3b8' }
            },
            y: {
                grid: { display: false },
                ticks: { color: '#f8fafc', font: { weight: 'bold' } }
            }
        }
    };

    const labels = ['Predicted Price', 'Locality Average', 'Market Min', 'Market Max'];

    const data = {
        labels,
        datasets: [
            {
                data: [predictedPrice, localityAverage, marketRange.min, marketRange.max],
                backgroundColor: [
                    'rgba(59, 130, 246, 0.8)',
                    'rgba(16, 185, 129, 0.8)',
                    'rgba(148, 163, 184, 0.5)',
                    'rgba(148, 163, 184, 0.8)',
                ],
                borderColor: [
                    '#3b82f6',
                    '#10b981',
                    '#94a3b8',
                    '#94a3b8',
                ],
                borderRadius: 8,
            },
        ],
    };

    return (
        <div style={{ marginTop: '2rem', padding: '1rem', background: 'rgba(15, 23, 42, 0.4)', borderRadius: '1rem' }}>
            <Bar options={options} data={data} />
        </div>
    );
};

export default PredictionChart;
