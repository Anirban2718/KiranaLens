# Quick Start Guide

Get the Kirana Cash Flow Underwriting System running in 5 minutes.

## 1️⃣ Setup Backend (2 minutes)

**Windows:**
```bash
cd d:\kiranaflow
python -m venv myenv
myenv\Scripts\activate
pip install -r requirements.txt
```

**Mac/Linux:**
```bash
cd ~/kiranaflow
python3 -m venv myenv
source myenv/bin/activate
pip install -r requirements.txt
```

## 2️⃣ Start Backend (1 minute)

```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## 3️⃣ Open Frontend (1 minute)

**Option A: Simple Server**
```bash
# In another terminal, from project root
cd frontend
python -m http.server 3000
```
Then visit: http://localhost:3000

**Option B: Direct File**
- Right-click `frontend/index.html`
- Open with browser
- Update API URL if needed in browser console

## 4️⃣ Test the System (1 minute)

1. **Add Location**: 28.7041, 77.1025 (Delhi, India)
2. **Upload 3-4 images**: Any store shelf images
3. **Click "Analyze Store"**
4. **Wait** for results (2-5 seconds)

## ✅ Success Indicators

- ✓ Frontend loads without errors
- ✓ Can upload and preview images
- ✓ Location input accepted
- ✓ API returns analysis results
- ✓ Results displayed with metrics

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Change port in uvicorn command
python -m uvicorn main:app --port 8001
# Update frontend API URL too
```

### Module Not Found
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Images Not Processing
- Ensure images are JPEG/PNG/WebP
- Check file size (< 10MB each)
- Try with 3-4 different images

### API Errors
```bash
# View detailed logs
# Check backend terminal for error messages
# Verify GOOGLE_MAPS_API_KEY in .env (optional)
```

## 🚀 Next Steps

1. **Try with Real Images**: Use photos of actual stores
2. **Explore Coordinates**: Test different locations
3. **Review Results**: Understand the drivers and risks
4. **Deploy**: Follow RAILWAY.md and VERCEL.md

## 📊 What to Test

1. **Image Processing**
   - Upload blurry vs clear images
   - Check quality score feedback
   - Verify consistency detection

2. **Location Impact**
   - Test high-traffic areas (malls, metro stations)
   - Test low-traffic areas (residential)
   - Note score changes

3. **Risk Detection**
   - Upload overstocked images (SDI > 95%)
   - Upload sparse images (SDI < 30%)
   - Check risk flags

4. **Recommendations**
   - Pre-approve scenario: High confidence, no risks
   - Verify scenario: Mixed signals
   - Reject scenario: Low confidence, multiple risks

## 🎯 Sample Coordinates

Use these for testing:

**Delhi**
- High traffic: 28.6139, 77.2090 (Connaught Place)
- Medium: 28.7041, 77.1025 (Dwarka)
- Low: 28.4595, 77.0541 (South Delhi)

**Mumbai**
- High traffic: 19.0760, 72.8777 (Bandra)
- Medium: 19.2183, 72.9781 (Andheri)
- Low: 19.1136, 72.8697 (Suburbs)

**Bangalore**
- High traffic: 12.9716, 77.5946 (Koramangala)
- Medium: 12.9352, 77.6246 (Indiranagar)
- Low: 12.8399, 77.6640 (Outskirts)

## 📸 Test Image Tips

Good images have:
- ✓ Clear view of shelves
- ✓ Good lighting
- ✓ Multiple products visible
- ✓ High resolution (480p+)
- ✓ Straight angle

Avoid:
- ✗ Blurry or rotated
- ✗ Dark or overexposed
- ✗ Empty shelves
- ✗ Zoomed in too much

## 💡 Pro Tips

1. **Faster Testing**: Use same images multiple times
2. **Debug Mode**: Open browser console (F12) to see API calls
3. **API Docs**: Visit http://localhost:8000/docs for interactive API
4. **Export Results**: Download JSON and HTML reports

## 🆘 Getting Help

If stuck:
1. Check terminal for error messages
2. Review README.md for detailed info
3. Check backend logs: `http://localhost:8000/health`
4. Verify all dependencies: `pip list | grep -E "fastapi|opencv|pydantic"`

---

**Pro Tip**: Running both servers in separate terminal windows keeps logs visible!
