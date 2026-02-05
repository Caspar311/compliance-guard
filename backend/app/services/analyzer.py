#  Copyright (c) 2024. Compliance Guard
#  
#  Permission is hereby granted, free of charge, to any person obtaining a copy
#  of this software and associated documentation files (the "Software"), to deal
#  in the Software without restriction, including without limitation the rights
#  to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
#  copies of the Software, and to permit persons to whom the Software is
#  furnished to do so, subject to the following conditions:
#  
#  The above copyright notice and this permission notice shall be included in all
#  copies or substantial portions of the Software.
#  
#  THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#  IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#  FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
#  AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
#  LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
#  OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
#  SOFTWARE.

from app.models.asset import CriticalityLevel


class ComplianceAnalyzer:
    """
    Service for analyzing asset data and suggesting compliance classifications.
    Capabilities include criticality assessment based on descriptions.
    """

    def assess_criticality(self, description: str) -> CriticalityLevel:
        """
        Analyzes the description to suggest a criticality level.
        
        This is a placeholder for future LLM integration. currently uses
        keyword matching.
        
        Args:
            description: The text description of the asset.
            
        Returns:
            CriticalityLevel: The suggested criticality level (ESSENTIAL, IMPORTANT, NON_CRITICAL).
        """
        desc_lower = description.lower()
        
        # Keywords indicating essential infrastructure
        essential_keywords = ['server', 'auth', 'firewall', 'patientendaten', 'backend', 'db', 'database']
        if any(keyword in desc_lower for keyword in essential_keywords):
            return CriticalityLevel.ESSENTIAL
            
        # Keywords indicating non-critical assets
        non_critical_keywords = ['drucker', 'kaffeemaschine', 'maus', 'tastatur', 'monitor']
        if any(keyword in desc_lower for keyword in non_critical_keywords):
            return CriticalityLevel.NON_CRITICAL
            
        # Default fallback
        return CriticalityLevel.IMPORTANT
