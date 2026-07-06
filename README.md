# Azure OCR Function App

A serverless Azure Functions application for automated Optical Character Recognition (OCR) processing of PDF documents using PaddleOCR's PP-OCRv6 Tiny model.

## Overview

This application provides a high-performance, cost-effective OCR solution that automatically processes PDF files stored in Azure Blob Storage. When a PDF is uploaded to the designated input container, the function triggers, extracts text from all pages, and saves the results as structured JSON output.

### Key Features

- **Automatic Processing**: Blob Storage trigger automatically processes incoming PDFs
- **High-Resolution OCR**: Renders PDFs at 200 DPI for optimal text recognition accuracy
- **Lightweight Model**: Uses PP-OCRv6 Tiny for efficient processing with minimal computational overhead
- **Multi-Page Support**: Processes all pages in a PDF document and returns structured per-page results
- **JSON Output**: Structured output format for easy integration with downstream systems
- **Application Monitoring**: Integrated Azure Application Insights for performance tracking and debugging
- **Environment Optimizations**: CPU-optimized with MKLDNN disabled for stable performance in Azure environment

## Technology Stack

- **Runtime**: Python 3.x
- **Cloud Platform**: Microsoft Azure Functions (Consumption Plan)
- **Storage**: Azure Blob Storage
- **OCR Engine**: PaddleOCR v3.7.0 (PP-OCRv6 Tiny)
- **PDF Processing**: PyMuPDF (fitz) v1.26.3
- **Monitoring**: Azure Application Insights

### Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| azure-functions | 1.23.0 | Azure Functions runtime |
| paddleocr | 3.7.0 | OCR engine and model management |
| paddlex | 3.7.2 | PaddleOCR utilities |
| paddlepaddle | 3.1.0 | Deep learning framework for PaddleOCR |
| pymupdf | 1.26.3 | PDF rendering and image extraction |
| opencv-python-headless | 4.11.0.86 | Image processing (headless for server environments) |
| numpy | 1.26.4 | Numerical computing |
| protobuf | 3.20.3 | Data serialization (PaddleOCR dependency) |

## Project Structure

```
ocr-azure-function/
├── function_app.py          # Main application code with OCR trigger function
├── requirements.txt         # Python dependencies
├── host.json               # Azure Functions runtime configuration
├── local.settings.json     # Local development settings and Azure credentials
├── .funcignore             # Files to exclude from deployment
├── .gitignore              # Git ignore rules
└── venv/                   # Python virtual environment (local development)
```

## Architecture

### Data Flow

```
Azure Blob Storage (Input)
    ↓
[blob_trigger: vehicle-ocr-response/input/{name}]
    ↓
PDF Validation & Loading
    ↓
Page Rendering (200 DPI)
    ↓
PP-OCRv6 Tiny Model Processing
    ↓
Text Extraction & Structuring
    ↓
JSON Output Generation
    ↓
Azure Blob Storage (Output)
    ↓
Application Insights (Monitoring)
```

### Trigger Configuration

- **Input Path**: `vehicle-ocr-response/input/{name}`
- **Output Path**: `vehicle-ocr-response/output/{name}.json`
- **Connection**: `AzureWebJobsStorage` (Azure Blob Storage)
- **File Type**: PDF documents

## Getting Started

### Prerequisites

- Python 3.9 or higher
- Azure account with:
  - Function App resource
  - Storage Account (for Blob Storage)
  - Application Insights instance (optional, for monitoring)
- Azure Functions Core Tools (for local development)
- Git

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ocr-azure-function
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure local settings**
   - Update `local.settings.json` with your Azure Storage connection string:
   ```json
   {
     "Values": {
       "AzureWebJobsStorage": "DefaultEndpointsProtocol=https;AccountName=<storage-account>;AccountKey=<account-key>;EndpointSuffix=core.windows.net"
     }
   }
   ```

5. **Run locally**
   ```bash
   func start
   ```

### Deployment to Azure

#### Option 1: Using Azure Functions Core Tools

```bash
# Login to Azure
az login

# Publish to Function App
func azure functionapp publish <function-app-name>
```

#### Option 2: Using Azure CLI

```bash
# Create deployment package
zip -r deploy.zip . -x "venv/*" ".git/*" "*.pyc" "__pycache__/*"

# Deploy using Azure CLI
az functionapp deployment source config-zip \
  --resource-group <resource-group> \
  --name <function-app-name> \
  --src-path deploy.zip
```

#### Option 3: Using GitHub Actions / CI/CD

Configure a workflow file to automatically deploy on push to main branch.

## Configuration

### Environment Variables

Key environment variables set in `local.settings.json`:

| Variable | Value | Purpose |
|----------|-------|---------|
| `AzureWebJobsStorage` | Storage connection string | Blob Storage access |
| `FUNCTIONS_WORKER_RUNTIME` | python | Python runtime specification |
| `FUNCTIONS_EXTENSION_VERSION` | ~4 | Azure Functions v4 |
| `PADDLE_DISABLE_MKLDNN` | 1 | Disable Intel MKL for stability |
| `FLAGS_use_mkldnn` | 0 | Alternative MKL disable flag |
| `OMP_NUM_THREADS` | 1 | Single-threaded execution for stability |
| `MKL_NUM_THREADS` | 1 | Single-threaded execution for stability |
| `PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION` | python | Python protobuf implementation |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | Insights connection string | Application Insights monitoring |

### Host Configuration (host.json)

- **Function Timeout**: 10 minutes (600 seconds)
- **Logging**: Application Insights enabled with sampling
- **Extension Bundle**: Microsoft.Azure.Functions.ExtensionBundle v4.x

## Usage

### Input Format

Upload a PDF file to the blob path:
```
vehicle-ocr-response/input/document.pdf
```

### Output Format

The function generates JSON output at:
```
vehicle-ocr-response/output/document.pdf.json
```

**Example Output:**
```json
{
  "document": "document.pdf",
  "pages": [
    {
      "page": 1,
      "rec_texts": [
        "Extracted text from page 1 line 1",
        "Extracted text from page 1 line 2",
        "..."
      ]
    },
    {
      "page": 2,
      "rec_texts": [
        "Extracted text from page 2 line 1",
        "..."
      ]
    }
  ]
}
```

### Processing Details

- **PDF Rendering**: PDFs are rendered to 200 DPI JPEG images for optimal OCR accuracy
- **Model**: PP-OCRv6 Tiny (lightweight, CPU-optimized)
- **Text Extraction**: All text lines detected on each page are collected
- **Error Handling**: Non-PDF files are skipped with informational logging
- **Performance**: Single-threaded execution for optimal performance in serverless environment

## Monitoring & Logging

### Application Insights

Monitor function execution through Azure Application Insights:

1. Navigate to your Function App in Azure Portal
2. View **Monitor** → **Application Insights**
3. Check **Logs** for detailed execution traces

### Log Levels

The application logs important events at different levels:

- **INFO**: Model loading, page processing, completion status
- **ERROR**: Processing failures (if any)

**Sample Log Messages:**
```
[MODEL] Loading PP-OCRv6 Tiny...
[MODEL] PP-OCRv6 Tiny Loaded Successfully.
[OCR] Processing: document.pdf
[OCR] Page 1
[OCR] Completed: 5 page(s) processed.
```

### Performance Metrics

Key metrics to monitor:

- **Execution Duration**: Time to process PDF (varies by page count and complexity)
- **Memory Usage**: Typically 500MB-1.5GB depending on PDF size
- **Success Rate**: Percentage of PDFs processed without errors

## Performance Optimization

### Current Optimizations

1. **Model Caching**: PP-OCRv6 Tiny model is loaded once and reused across invocations
2. **Thread Limiting**: Single-threaded execution (OMP_NUM_THREADS=1) for stability
3. **MKLDNN Disabled**: Prevents CPU instruction set conflicts in Azure environment
4. **Lightweight Model**: PP-OCRv6 Tiny provides good accuracy with minimal resource usage
5. **High-Resolution Rendering**: 200 DPI balances accuracy and processing time

### Performance Characteristics

| Metric | Typical Value |
|--------|---------------|
| Model Load Time | 20-30 seconds (first invocation only, cached after) |
| Processing per Page | 1-3 seconds (varies with content complexity) |
| Memory Usage | 500MB-1.5GB |
| Cold Start (first) | ~45-60 seconds |
| Warm Start | ~1-5 seconds + processing time |

## Troubleshooting

### Common Issues

#### Issue: "MKLDNN Related Errors"
**Solution**: Verify `PADDLE_DISABLE_MKLDNN=1` and `FLAGS_use_mkldnn=0` are set in environment variables.

#### Issue: "Storage Connection String Error"
**Solution**: Ensure `AzureWebJobsStorage` is properly configured in `local.settings.json` or Function App settings.

#### Issue: "PDF Processing Fails"
**Solution**: Verify:
- PDF file is not corrupted
- File size is reasonable (not extremely large)
- Storage connection has proper permissions

#### Issue: "High Memory Usage"
**Solution**: 
- Reduce DPI if appropriate (currently 200 DPI)
- Process PDFs sequentially if deploying multiple functions
- Consider scaling up to Premium plan for higher memory

### Debugging

1. **Enable detailed logging**: Check Application Insights traces
2. **Local testing**: Use `func start` to test locally before deployment
3. **Check storage permissions**: Ensure Function App has read/write access to Blob Storage

## Maintenance

### Dependencies Update

To check for package updates:
```bash
pip list --outdated
```

To update all packages:
```bash
pip install -U -r requirements.txt
```

**Note**: Test thoroughly after updating PaddleOCR or related ML packages, as they may affect accuracy and performance.

### Model Updates

PaddleOCR automatically downloads the latest model version. To explicitly manage model versions:

```python
# In function_app.py, modify get_pipeline():
_PIPELINE = PaddleOCR(
    ocr_version="PP-OCRv6",  # Specify version here
    text_detection_model_name="PP-OCRv6_tiny_det",
    text_recognition_model_name="PP-OCRv6_tiny_rec",
)
```

## Security Considerations

1. **Storage Access**: Use managed identities instead of connection strings when possible
2. **Secrets Management**: Use Azure Key Vault for sensitive credentials in production
3. **Access Control**: Restrict Blob Storage access via network rules and IAM
4. **Logging**: Be cautious with sensitive data in logs; avoid logging file contents
5. **HTTPS**: All Azure services use HTTPS by default

## Cost Optimization

- **Consumption Plan**: Pay only for execution time and storage operations
- **Model Efficiency**: PP-OCRv6 Tiny is designed for cost-effective processing
- **Timeout**: 10-minute timeout prevents runaway costs from hanging functions
- **Application Insights**: Sampling enabled to reduce logging costs

Typical monthly costs depend on:
- Number of PDFs processed
- Average processing time
- Storage volume

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/improvement`)
3. Make your changes and test locally
4. Commit with clear messages (`git commit -m 'Add feature: ...'`)
5. Push to your fork (`git push origin feature/improvement`)
6. Open a Pull Request

## License

[Specify your license here - e.g., MIT, Apache 2.0]

## Support

For issues, questions, or suggestions:

- **Bug Reports**: Open an issue in the repository
- **Feature Requests**: Create an issue with the `enhancement` label
- **Documentation**: Submit PRs for documentation improvements

## Related Resources

- [Azure Functions Documentation](https://learn.microsoft.com/en-us/azure/azure-functions/)
- [PaddleOCR GitHub](https://github.com/PaddlePaddle/PaddleOCR)
- [Azure Storage Trigger Binding](https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-storage-blob-trigger)
- [PyMuPDF Documentation](https://pymupdf.readthedocs.io/)

---

**Last Updated**: 2026-07-06
**Version**: 1.0.0
