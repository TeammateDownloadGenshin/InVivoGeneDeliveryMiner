#!/usr/bin/env python3
"""
PubMed-based In Vivo Gene Delivery Literature Analysis Pipeline
Using PubMed library to search and extract delivery methods with GPT
"""

import json
import csv
import time
from typing import List, Dict, Optional
import openai
from datetime import datetime
import os
from dataclasses import dataclass
from Bio import Entrez
from Bio import Medline
from concurrent.futures import ThreadPoolExecutor, as_completed

@dataclass
class Paper:
    pmid: str
    doi: Optional[str]
    title: str
    abstract: str
    publication_date: Optional[str] = None
    delivery_method: Optional[str] = None

class PubMedSearcher:
    """PubMed search using Biopython library"""
    
    def __init__(self, email: str):
        Entrez.email = email
        
    def search_papers(self, query: str, max_results: int = 10000) -> List[str]:
        """Search PubMed and return PMID list"""
        print(f"Searching PubMed with query: {query}")
        
        # Search PubMed with retstart to get more results
        all_pmids = []
        batch_size = 10000  # PubMed's max per request
        
        for start in range(0, max_results, batch_size):
            current_batch_size = min(batch_size, max_results - start)
            handle = Entrez.esearch(db="pubmed", term=query, retstart=start, retmax=current_batch_size, sort="date")
            record = Entrez.read(handle)
            handle.close()
            
            batch_pmids = record["IdList"]
            all_pmids.extend(batch_pmids)
            
            print(f"Batch {start//batch_size + 1}: Retrieved {len(batch_pmids)} PMIDs")
            
            # Stop if we got fewer results than requested
            if len(batch_pmids) < current_batch_size:
                break
        
        print(f"Total PMIDs found: {len(all_pmids)}")
        return all_pmids
    
    def fetch_paper_details(self, pmid: str) -> Optional[Paper]:
        """Fetch detailed information for a single paper using Medline"""
        try:
            # Fetch paper details
            handle = Entrez.efetch(db="pubmed", id=pmid, rettype="medline", retmode="text")
            record = Medline.read(handle)
            handle.close()
            
            # Extract information
            title = record.get("TI", "")
            abstract = record.get("AB", "")
            doi = record.get("LID", "")  # DOI field
            
            # Extract publication date
            publication_date = None
            if "DP" in record:
                publication_date = record["DP"]
            elif "EDAT" in record:
                # Use electronic publication date if available
                publication_date = record["EDAT"][:4]  # Just the year
            
            if title and abstract:
                return Paper(
                    pmid=pmid,
                    doi=doi,
                    title=title,
                    abstract=abstract,
                    publication_date=publication_date
                )
            else:
                print(f"PMID {pmid} missing title or abstract")
                return None
                
        except Exception as e:
            print(f"Error fetching PMID {pmid}: {e}")
            return None

class KeywordExtractor:
    """Keyword-based delivery method extractor for non-viral vectors only"""
    
    def __init__(self):
        # Only non-viral vectors as specified
        self.methods = {
            'LNP': ['lipid nanoparticle', 'lnp', 'liposome', 'lipid-based', 'lipid vector', 'lipid carrier', 'lipid formulation'],
            'Polymer_Vector': ['polymer-based', 'polymeric vector', 'polymer nanoparticle', 'polymeric nanoparticle', 'polymer carrier'],
            'Gold_Vector': ['gold-based', 'gold nanoparticle', 'gold nanorod', 'gold nanoshell', 'gold vector'],
            'VLP': ['virus-like particle', 'vlp', 'virus like particle', 'viral particle'],
            'MOF': ['metal-organic framework', 'mof', 'metal organic framework', 'coordination polymer'],
            'Protein_Nanomaterial': ['protein nanoparticle', 'protein nanocarrier', 'protein delivery vector', 'protein-based nanoparticle', 'protein-based carrier', 'protein-based vector', 'protein-coated nanoparticle', 'protein-functionalized', 'protein-conjugated', 'albumin nanoparticle', 'transferrin nanoparticle', 'antibody nanoparticle'],
            'Magnetic_Nanoparticle': ['magnetic nanoparticle', 'magnetic nano', 'magnetic carrier', 'magnetic vector', 'iron oxide']
        }
    
    def has_delivery_method(self, paper: Paper) -> bool:
        """Check if paper contains at least one of the required non-viral delivery methods"""
        text = f"{paper.title} {paper.abstract}".lower()
        
        # Check for specific non-viral methods
        for method_name, keywords in self.methods.items():
            if any(kw in text for kw in keywords):
                return True
        
        # Also check for broader non-viral terms
        broad_non_viral_terms = [
            'non-viral', 'nonviral', 'non viral', 'synthetic', 'artificial',
            'nanoparticle', 'nano', 'particle', 'liposome', 'polymer',
            'gold', 'magnetic', 'protein', 'metal-organic', 'mof'
        ]
        
        if any(term in text for term in broad_non_viral_terms):
            return True
            
        return False
    
    def is_in_vivo_gene_delivery_paper(self, paper: Paper) -> bool:
        """Verify that the paper is actually about in vivo gene delivery"""
        text = f"{paper.title} {paper.abstract}".lower()
        
        # Must contain ALL three core terms: "delivery", "in vivo", and "gene"
        has_delivery = 'delivery' in text
        has_in_vivo = 'in vivo' in text or 'in-vivo' in text
        has_gene = 'gene' in text
        
        # Additional check for broader in vivo terms if core terms are present
        if has_delivery and has_in_vivo and has_gene:
            # Check if it's actually about gene delivery (not just mentioning these words)
            gene_delivery_terms = [
                'gene delivery', 'gene therapy', 'transfection', 'transduction', 
                'gene transfer', 'dna delivery', 'rna delivery', 'gene expression', 
                'gene silencing', 'gene editing', 'nucleic acid delivery',
                'plasmid delivery', 'oligonucleotide delivery', 'sirna delivery',
                'crispr delivery', 'gene knockdown', 'gene overexpression',
                'therapeutic gene', 'gene delivery system', 'gene carrier',
                'gene vector', 'gene transfer system', 'nucleic acid therapy'
            ]
            has_gene_delivery_context = any(term in text for term in gene_delivery_terms)
            
            # Debug info
            if not has_delivery:
                print(f"    ✗ Missing 'delivery'")
            if not has_in_vivo:
                print(f"    ✗ Missing 'in vivo'")
            if not has_gene:
                print(f"    ✗ Missing 'gene'")
            if not has_gene_delivery_context:
                print(f"    ✗ Missing gene delivery context")
            
            return has_gene_delivery_context
        else:
            # Debug info for missing core terms
            if not has_delivery:
                print(f"    ✗ Missing 'delivery'")
            if not has_in_vivo:
                print(f"    ✗ Missing 'in vivo'")
            if not has_gene:
                print(f"    ✗ Missing 'gene'")
            return False
    
    def extract_delivery_method(self, paper: Paper) -> str:
        """Extract delivery method using intelligent keyword matching"""
        text = f"{paper.title} {paper.abstract}".lower()
        
        # Extract delivery method with improved scoring
        method = "Undetermined"
        method_score = 0
        method_matches = []
        
        for method_name, keywords in self.methods.items():
            matches = [kw for kw in keywords if kw in text]
            if matches:
                score = len(matches) + (0.5 if any(kw in paper.title.lower() for kw in matches) else 0)
                method_matches.append((method_name, score, matches))
        
        if method_matches:
            # Sort by score and use the highest
            method_matches.sort(key=lambda x: x[1], reverse=True)
            method = method_matches[0][0]
            method_score = method_matches[0][1]
        
        # Enhanced context inference for unclear cases
        if method == "Undetermined":
            method = self._infer_method_from_context(text)
        
        # Debug information
        if method_score > 0:
            print(f"  Method: {method} (score: {method_score:.1f})")
        
        return method
    
    def _infer_method_from_context(self, text: str) -> str:
        """Infer delivery method from context when keywords are unclear"""
        if any(word in text for word in ['lipid', 'liposome', 'fat']):
            return "LNP"
        elif any(word in text for word in ['polymer', 'polymeric', 'plastic']):
            return "Polymer_Vector"
        elif any(word in text for word in ['gold', 'au']):
            return "Gold_Vector"
        elif any(word in text for word in ['virus-like', 'vlp']):
            return "VLP"
        elif any(word in text for word in ['metal-organic', 'mof', 'coordination']):
            return "MOF"
        elif any(word in text for word in ['peptide', 'amino acid']):
            # Only check for specific protein delivery terms, not general protein mentions
            if any(term in text for term in ['protein nanoparticle', 'protein nanocarrier', 'protein delivery']):
                return "Protein_Nanomaterial"
            else:
                return "Undetermined"
        elif any(word in text for word in ['magnetic', 'iron', 'ferro']):
            return "Magnetic_Nanoparticle"
        else:
            return "Undetermined"
    
    def extract_batch(self, papers: List[Paper], max_workers: int = 5) -> List[str]:
        """Process multiple papers in parallel using keyword extraction"""
        print(f"Processing {len(papers)} papers with keyword extraction...")
        
        # Use ThreadPoolExecutor for parallel processing
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all papers for processing
            future_to_paper = {
                executor.submit(self.extract_delivery_method, paper): i
                for i, paper in enumerate(papers)
            }
            
            # Initialize results list
            results = [None] * len(papers)
            
            # Collect results as they complete
            for future in as_completed(future_to_paper):
                paper_index = future_to_paper[future]
                try:
                    result = future.result()
                    results[paper_index] = result
                    print(f"Paper {paper_index + 1} processed: {result}")
                except Exception as e:
                    print(f"Paper {paper_index + 1} failed: {e}")
                    results[paper_index] = "Undetermined"
        
        return results

def main():
    # Configuration
    OPENAI_API_KEY = "sk-your_actual_api_key_here"
    
    if not OPENAI_API_KEY or OPENAI_API_KEY == "sk-your_actual_api_key_here":
        print("Please set correct OPENAI_API_KEY in the script")
        print("Get it from: https://platform.openai.com/api-keys")
        return
    
    # Initialize
    pubmed_searcher = PubMedSearcher("your_email@example.com")
    extractor = KeywordExtractor()
    
    # Search query - must contain ALL three core terms: "in vivo", "gene", and "delivery"
    query = '("in vivo" AND "gene" AND "delivery") AND ("2020"[Date - Publication] : "2025"[Date - Publication])'
    
    print("Starting PubMed search for in vivo gene delivery papers...")
    print("Note: Papers will be filtered to include only those with BOTH in vivo gene delivery AND non-viral delivery methods")
    pmid_list = pubmed_searcher.search_papers(query, max_results=10000)  # Set upper limit to 10000 papers
    
    papers = []
    filtered_papers = []
    print(f"Fetching paper details...")
    
    # Statistics for filtering
    total_papers = 0
    in_vivo_gene_delivery_count = 0
    non_viral_delivery_count = 0
    final_filtered_count = 0
    
    for i, pmid in enumerate(pmid_list):
        print(f"Processing {i+1}/{len(pmid_list)}: PMID {pmid}")
        
        paper = pubmed_searcher.fetch_paper_details(pmid)
        if paper:
            papers.append(paper)
            total_papers += 1
            
            # Pre-filter: must satisfy BOTH in vivo gene delivery AND non-viral delivery method
            if extractor.is_in_vivo_gene_delivery_paper(paper):
                in_vivo_gene_delivery_count += 1
                if extractor.has_delivery_method(paper):
                    filtered_papers.append(paper)
                    final_filtered_count += 1
                    print(f"  ✓ In vivo gene delivery + non-viral delivery method")
                else:
                    non_viral_delivery_count += 1
                    print(f"  ✗ In vivo gene delivery but no non-viral delivery method")
            else:
                print(f"  ✗ Not in vivo gene delivery paper")
        
        # Avoid API limits
        time.sleep(0.1)
        
        # Process all papers found (no early stopping)
    
    # Print filtering statistics
    print(f"\n=== Filtering Statistics ===")
    print(f"Total papers processed: {total_papers}")
    print(f"Papers with in vivo gene delivery: {in_vivo_gene_delivery_count} ({in_vivo_gene_delivery_count/total_papers*100:.1f}%)")
    print(f"Papers with non-viral delivery methods: {final_filtered_count} ({final_filtered_count/total_papers*100:.1f}%)")
    print(f"Final filtered papers: {len(filtered_papers)}")
    
    print(f"Successfully retrieved {len(papers)} papers")
    print(f"Papers with non-viral delivery methods: {len(filtered_papers)}")
    
    # Use all filtered papers for analysis
    papers = filtered_papers  # Process all found papers
    
    # Extract delivery methods using keyword-based parallel processing
    print("Starting keyword-based parallel extraction of delivery methods...")
    method_results = extractor.extract_batch(papers, max_workers=5)
    
    # Assign results to each paper
    for i, delivery_method in enumerate(method_results):
        if i < len(papers):
            papers[i].delivery_method = delivery_method
    
    # Output results
    print("\n=== Extraction Results ===")
    
    # Save to CSV
    csv_filename = f"pubmed_nonviral_in_vivo_gene_delivery_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['PMID', 'Title', 'Year', 'Delivery Method'])
        
        for paper in papers:
            pmid = paper.pmid
            title = paper.title[:100] + "..." if len(paper.title) > 100 else paper.title
            year = paper.publication_date if paper.publication_date else "Unknown"
            delivery_method = paper.delivery_method if paper.delivery_method else "Undetermined"
            
            writer.writerow([pmid, title, year, delivery_method])
            
            # Console output
            print(f"PMID: {pmid} | {title[:50]}... | {year} | {delivery_method}")
    
    print(f"\nResults saved to: {csv_filename}")
    
    # Statistics and analysis
    valid_methods = [p for p in papers if p.delivery_method and p.delivery_method != "Undetermined"]
    
    print(f"\n=== Extraction Statistics ===")
    print(f"Total papers: {len(papers)}")
    print(f"Papers with identified delivery methods: {len(valid_methods)} ({len(valid_methods)/len(papers)*100:.1f}%)")
    
    # Method distribution and percentage calculation
    method_counts = {}
    for paper in papers:
        method = paper.delivery_method if paper.delivery_method else "Undetermined"
        method_counts[method] = method_counts.get(method, 0) + 1
    
    print(f"\n=== Non-Viral Vector Distribution ===")
    print(f"Total papers analyzed: {len(papers)}")
    
    # Calculate and display percentages for each method
    sorted_methods = sorted(method_counts.items(), key=lambda x: x[1], reverse=True)
    for method, count in sorted_methods:
        percentage = (count / len(papers)) * 100
        print(f"  {method}: {count} papers ({percentage:.1f}%)")
    
    # Summary of the seven non-viral materials
    print(f"\n=== Summary of Seven Non-Viral Materials ===")
    non_viral_materials = ['LNP', 'Polymer_Vector', 'Gold_Vector', 'VLP', 'MOF', 'Protein_Nanomaterial', 'Magnetic_Nanoparticle']
    
    total_identified = sum(method_counts.get(material, 0) for material in non_viral_materials)
    print(f"Total papers using the seven non-viral materials: {total_identified}")
    print(f"Coverage: {total_identified/len(papers)*100:.1f}% of all papers")
    
    for material in non_viral_materials:
        count = method_counts.get(material, 0)
        percentage = (count / len(papers)) * 100
        print(f"  {material}: {count} papers ({percentage:.1f}%)")

if __name__ == "__main__":
    main()
