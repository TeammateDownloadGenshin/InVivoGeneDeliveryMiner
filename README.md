# PubMed-based In Vivo Gene Delivery Literature Analysis Pipeline

A comprehensive Python pipeline for analyzing scientific literature on in vivo gene delivery using non-viral vectors, based on PubMed data extraction and intelligent keyword analysis.

## 🎯 Project Overview

This project automatically searches PubMed for scientific papers related to in vivo gene delivery and categorizes them based on their non-viral delivery methods. It focuses on seven key non-viral material categories:

- **LNP** (Lipid Nanoparticles)
- **Polymer_Vector** (Polymer-based vectors)
- **Gold_Vector** (Gold-based nanoparticles)
- **VLP** (Virus-like particles)
- **MOF** (Metal-organic frameworks)
- **Protein_Nanomaterial** (Protein-based nanoparticles)
- **Magnetic_Nanoparticle** (Magnetic nanoparticles)

## 🚀 Features

- **Automated PubMed Search**: Searches for papers containing "in vivo", "gene", and "delivery" from 2020-2025
- **Intelligent Filtering**: Automatically filters papers to include only those with non-viral delivery methods
- **Parallel Processing**: Uses multi-threading for efficient keyword extraction
- **Comprehensive Analysis**: Provides detailed statistics and distribution analysis
- **CSV Export**: Exports results with PMID, title, publication year, and delivery method classification

## 📋 Requirements

- Python 3.7+
- NCBI PubMed API access (free)
- OpenAI API key (optional, for future GPT integration)

## 🛠️ Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd pubmed_project
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
# Set your OpenAI API key (optional)
export OPENAI_API_KEY="your_api_key_here"

# Or modify config.py directly
```

## ⚙️ Configuration

Edit `config.py` to customize:
- PubMed search parameters
- Delivery method keywords
- Processing settings
- Output options

Key configuration options:
- `PUBMED_EMAIL`: Your email for NCBI API access
- `SEARCH_QUERY`: PubMed search query
- `MAX_WORKERS`: Number of parallel processing threads
- `DELIVERY_METHODS`: Customizable keyword mappings

## 🚀 Usage

### Basic Usage

Run the main pipeline:
```bash
python main.py
```

### What Happens

1. **Search Phase**: Queries PubMed for in vivo gene delivery papers
2. **Filtering Phase**: Filters papers to include only non-viral delivery methods
3. **Analysis Phase**: Extracts delivery methods using keyword analysis
4. **Output Phase**: Generates CSV report and console statistics

### Output

- **Console**: Real-time processing updates and final statistics
- **CSV File**: Timestamped file with paper details and classifications
- **Statistics**: Distribution analysis of delivery methods

## 📊 Output Format

The pipeline generates a CSV file with columns:
- `PMID`: PubMed identifier
- `Title`: Paper title (truncated to 100 characters)
- `Year`: Publication year
- `Delivery Method`: Classified delivery method

## 🔍 Search Criteria

Papers must contain **ALL** of the following:
- "delivery" (delivery mechanism)
- "in vivo" (in vivo studies)
- "gene" (gene-related research)
- Non-viral delivery method keywords

## 📈 Analysis Results

The pipeline provides:
- Total papers processed
- Filtering statistics
- Delivery method distribution
- Coverage percentages for each material type
- Summary of seven non-viral materials

## 🏗️ Architecture

### Core Classes

- **`PubMedSearcher`**: Handles PubMed API interactions
- **`KeywordExtractor`**: Performs intelligent keyword analysis
- **`Paper`**: Data structure for paper information

### Processing Flow

1. PubMed search → PMID list
2. Paper detail fetching → Paper objects
3. Content filtering → Valid papers
4. Keyword extraction → Delivery method classification
5. Results compilation → CSV export

## 🔧 Customization

### Adding New Delivery Methods

Edit `config.py` to add new delivery method categories:

```python
DELIVERY_METHODS = {
    'New_Method': ['keyword1', 'keyword2', 'keyword3'],
    # ... existing methods
}
```

### Modifying Search Query

Update the search query in `config.py`:

```python
SEARCH_QUERY = '("your" AND "custom" AND "query")'
```

### Adjusting Processing Parameters

Modify processing settings:

```python
MAX_WORKERS = 10  # Increase parallel processing
PUBMED_DELAY = 0.05  # Reduce delay between requests
```

## 📝 Logging

The pipeline provides detailed logging:
- Search progress updates
- Filtering statistics
- Processing results
- Error handling information

## 🚨 Rate Limiting

- PubMed API: 0.1 second delay between requests
- Configurable delays to avoid API limits
- Batch processing for efficient data retrieval

## 🔒 Privacy & Security

- No personal data is collected
- API keys should be stored as environment variables
- PubMed data is publicly available scientific literature

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

[Add your license information here]

## 🙏 Acknowledgments

- NCBI for providing PubMed API access
- Biopython community for the excellent library
- Scientific community for the research papers analyzed

## 📞 Support

For issues and questions:
- Create an issue in the repository
- Check the configuration file for common problems
- Verify your PubMed API access

## 🔮 Future Enhancements

- GPT integration for advanced text analysis
- Web interface for interactive analysis
- Machine learning-based classification
- Integration with other scientific databases
- Advanced visualization capabilities
