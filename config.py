#!/usr/bin/env python3
"""
Configuration file for PubMed-based In Vivo Gene Delivery Literature Analysis Pipeline
"""

import os
from typing import Dict, List

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "sk-your_actual_api_key_here")

# PubMed Configuration
PUBMED_EMAIL = "your_email@example.com"  # Required for NCBI API access
PUBMED_MAX_RESULTS = 10000
PUBMED_BATCH_SIZE = 10000  # PubMed's max per request
PUBMED_DELAY = 0.1  # Delay between requests to avoid API limits

# Search Query Configuration
SEARCH_QUERY = '("in vivo" AND "gene" AND "delivery") AND ("2020"[Date - Publication] : "2025"[Date - Publication])'

# Processing Configuration
MAX_WORKERS = 5  # Number of parallel workers for keyword extraction
CSV_ENCODING = 'utf-8'

# Non-viral delivery method keywords
DELIVERY_METHODS = {
    'LNP': [
        'lipid nanoparticle', 'lnp', 'liposome', 'lipid-based', 'lipid vector', 
        'lipid carrier', 'lipid formulation'
    ],
    'Polymer_Vector': [
        'polymer-based', 'polymeric vector', 'polymer nanoparticle', 
        'polymeric nanoparticle', 'polymer carrier'
    ],
    'Gold_Vector': [
        'gold-based', 'gold nanoparticle', 'gold nanorod', 'gold nanoshell', 'gold vector'
    ],
    'VLP': [
        'virus-like particle', 'vlp', 'virus like particle', 'viral particle'
    ],
    'MOF': [
        'metal-organic framework', 'mof', 'metal organic framework', 'coordination polymer'
    ],
    'Protein_Nanomaterial': [
        'protein nanoparticle', 'protein nanocarrier', 'protein delivery vector',
        'protein-based nanoparticle', 'protein-based carrier', 'protein-based vector',
        'protein-coated nanoparticle', 'protein-functionalized', 'protein-conjugated',
        'albumin nanoparticle', 'transferrin nanoparticle', 'antibody nanoparticle'
    ],
    'Magnetic_Nanoparticle': [
        'magnetic nanoparticle', 'magnetic nano', 'magnetic carrier', 
        'magnetic vector', 'iron oxide'
    ]
}

# Broad non-viral terms for initial filtering
BROAD_NON_VIRAL_TERMS = [
    'non-viral', 'nonviral', 'non viral', 'synthetic', 'artificial',
    'nanoparticle', 'nano', 'particle', 'liposome', 'polymer',
    'gold', 'magnetic', 'protein', 'metal-organic', 'mof'
]

# Gene delivery context terms
GENE_DELIVERY_TERMS = [
    'gene delivery', 'gene therapy', 'transfection', 'transduction',
    'gene transfer', 'dna delivery', 'rna delivery', 'gene expression',
    'gene silencing', 'gene editing', 'nucleic acid delivery',
    'plasmid delivery', 'oligonucleotide delivery', 'sirna delivery',
    'crispr delivery', 'gene knockdown', 'gene overexpression',
    'therapeutic gene', 'gene delivery system', 'gene carrier',
    'gene vector', 'gene transfer system', 'nucleic acid therapy'
]

# Output Configuration
OUTPUT_DIR = "output"
CSV_FILENAME_PREFIX = "pubmed_nonviral_in_vivo_gene_delivery"

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"

# Validation Configuration
MIN_TITLE_LENGTH = 1
MIN_ABSTRACT_LENGTH = 1
