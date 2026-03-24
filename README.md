# AEP Schema Creator

Automate Adobe Experience Platform schema creation by uploading an Excel file with column names and data types.

---

## Quick Start (Local)

```bash
pip install -r requirements.txt
python server.py
```
Open [http://localhost:5000](http://localhost:5000)

---

## Deploy to Render (Recommended — Free)

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "AEP Schema Creator"
   git remote add origin https://github.com/YOUR_USERNAME/aep-schema-creator.git
   git push -u origin main
   ```

2. **Deploy on Render**
   - Go to [render.com](https://render.com) → **New** → **Web Service**
   - Connect your GitHub repo
   - Settings will auto-detect from `Procfile`:
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `gunicorn server:app --bind 0.0.0.0:$PORT --workers 2`
   - Click **Create Web Service**
   - Your app will be live at `https://aep-schema-creator.onrender.com`

---

## Deploy to Railway

1. Push to GitHub (same steps as above)
2. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub**
3. Select your repo → Railway auto-detects the `Procfile`
4. Click **Deploy** → get a public URL

---

## Deploy with Docker

```bash
# Build the image
docker build -t aep-schema-creator .

# Run the container
docker run -p 5000:5000 aep-schema-creator
```

Open [http://localhost:5000](http://localhost:5000)

### Push to Docker Hub (optional)
```bash
docker tag aep-schema-creator YOUR_DOCKERHUB_USER/aep-schema-creator
docker push YOUR_DOCKERHUB_USER/aep-schema-creator
```

---

## Sample Files

| File | Generate with | Purpose |
|------|--------------|---------|
| `sample_schema_template.xlsx` | `python generate_sample.py` | Template for schema upload |
| `sample_test_data.csv` | `python generate_test_data.py` | 50 test records for data ingestion |

---

## Excel Format

Your upload file needs just **two columns**:

| Column Name | Data Type |
|-------------|-----------|
| B2C.firstName | string |
| B2C.address.city | string |
| B2C.loyaltyPoints | integer |
| B2C.totalSpend | number |
| B2C.emailOptIn | boolean |
| B2C.dateOfBirth | date |
| B2C.lastLoginDate | datetime |

Supported types: `string`, `integer`, `number`, `boolean`, `date`, `datetime`, `object`, `array`
