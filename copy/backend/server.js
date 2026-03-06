const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const app = express();
const PORT = 5000;

app.use(cors());
app.use(bodyParser.json());

// Load metadata for feature enrichment and UI dropdowns
const metadataPath = path.join(__dirname, '../ml/app_metadata.json');
const appMetadata = JSON.parse(fs.readFileSync(metadataPath, 'utf8'));

app.get('/api/metadata', (req, res) => {
    res.json(appMetadata);
});

app.post('/api/predict', (req, res) => {
    const userInput = req.body;

    // STEP 1: Feature Enrichment
    // Find locality statistics from metadata
    const localityStats = appMetadata.localities.find(l =>
        l.city === userInput.city && l.locality === userInput.locality
    );

    if (!localityStats) {
        return res.status(400).json({ error: "Invalid city or locality" });
    }

    // Prepare full feature vector for Python
    const typeWeights = {
        'apartment': 1.0,
        'independent_house': 1.20,
        'villa': 1.45
    };
    const weight = typeWeights[userInput.property_type] || 1.0;

    const locality_avg_price = localityStats.locality_avg_price;
    const locality_listing_count = localityStats.locality_listing_count;

    // We'll let the user provide area_sqft, and we compute the vs-locality feature
    // Note: The model expects 'price_per_sqft' even though it's predicting total price
    // We can estimate 'price_per_sqft' as the locality average for the input vector
    // OR we can pass it as 0 since XGBoost handles it, but better to use a benchmark
    // We adjust the input features to reflect the premium vs the locality average
    const features = {
        ...userInput,
        price_per_sqft: Math.round(locality_avg_price * weight),
        locality_avg_price: locality_avg_price,
        price_vs_locality_avg: weight,
        locality_listing_count: locality_listing_count
    };

    // STEP 2: Call Python Prediction Script
    const pythonProcess = spawn('python', [path.join(__dirname, '../ml/predict.py')]);

    pythonProcess.stdin.write(JSON.stringify(features));
    pythonProcess.stdin.end();

    let dataString = '';
    pythonProcess.stdout.on('data', (data) => {
        dataString += data.toString();
    });

    pythonProcess.on('close', (code) => {
        try {
            const prediction = JSON.parse(dataString);

            if (prediction.error) {
                return res.status(500).json(prediction);
            }

            const price = prediction.predicted_price;

            // Format Response
            const formatPrice = (p) => {
                return p >= 10000000
                    ? `₹${(p / 10000000).toFixed(2)} Cr`
                    : `₹${(p / 100000).toFixed(2)} Lac`;
            };

            const response = {
                predicted_price: Math.round(price),
                predicted_price_display: formatPrice(price),
                estimated_price_per_sqft: Math.round(price / userInput.area_sqft),
                locality_average_price: Math.round(locality_avg_price),
                market_range: {
                    min: Math.round(localityStats.min_price_sqft),
                    max: Math.round(localityStats.max_price_sqft)
                }
            };

            res.json(response);
        } catch (e) {
            res.status(500).json({ error: "Failed to parse prediction output", details: dataString });
        }
    });
});

app.listen(PORT, () => {
    console.log(`Backend server running on http://localhost:${PORT}`);
});
