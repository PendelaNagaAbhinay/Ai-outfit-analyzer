import numpy as np

class OccasionMatcher:
    """Matches outfits to appropriate occasions"""
    
    def __init__(self):
        self.occasions = [
            {
                'name': 'Job Interview',
                'formality': 95,
                'preferred_styles': ['Formal', 'Business Casual'],
                'color_preferences': 'conservative',
                'fit_importance': 0.35
            },
            {
                'name': 'Office/Work',
                'formality': 70,
                'preferred_styles': ['Business Casual', 'Formal'],
                'color_preferences': 'professional',
                'fit_importance': 0.30
            },
            {
                'name': 'Business Meeting',
                'formality': 85,
                'preferred_styles': ['Formal', 'Business Casual'],
                'color_preferences': 'conservative',
                'fit_importance': 0.35
            },
            {
                'name': 'Casual Outing',
                'formality': 30,
                'preferred_styles': ['Casual', 'Streetwear'],
                'color_preferences': 'any',
                'fit_importance': 0.20
            },
            {
                'name': 'Dinner Date',
                'formality': 60,
                'preferred_styles': ['Business Casual', 'Party/Evening'],
                'color_preferences': 'attractive',
                'fit_importance': 0.30
            },
            {
                'name': 'Wedding',
                'formality': 80,
                'preferred_styles': ['Formal', 'Party/Evening'],
                'color_preferences': 'elegant',
                'fit_importance': 0.35
            },
            {
                'name': 'Cocktail Party',
                'formality': 75,
                'preferred_styles': ['Party/Evening', 'Business Casual'],
                'color_preferences': 'vibrant',
                'fit_importance': 0.30
            },
            {
                'name': 'Birthday Party',
                'formality': 50,
                'preferred_styles': ['Casual', 'Party/Evening'],
                'color_preferences': 'fun',
                'fit_importance': 0.25
            },
            {
                'name': 'Gym/Workout',
                'formality': 5,
                'preferred_styles': ['Sporty'],
                'color_preferences': 'any',
                'fit_importance': 0.40
            },
            {
                'name': 'Coffee Meet',
                'formality': 25,
                'preferred_styles': ['Casual', 'Streetwear'],
                'color_preferences': 'relaxed',
                'fit_importance': 0.15
            },
            {
                'name': 'Music Festival',
                'formality': 15,
                'preferred_styles': ['Streetwear', 'Casual'],
                'color_preferences': 'bold',
                'fit_importance': 0.10
            },
            {
                'name': 'Beach/Pool',
                'formality': 5,
                'preferred_styles': ['Casual', 'Sporty'],
                'color_preferences': 'bright',
                'fit_importance': 0.20
            },
            {
                'name': 'Art Gallery Opening',
                'formality': 55,
                'preferred_styles': ['Business Casual', 'Streetwear'],
                'color_preferences': 'creative',
                'fit_importance': 0.25
            },
            {
                'name': 'Brunch',
                'formality': 40,
                'preferred_styles': ['Casual', 'Business Casual'],
                'color_preferences': 'fresh',
                'fit_importance': 0.20
            },
            {
                'name': 'Networking Event',
                'formality': 75,
                'preferred_styles': ['Business Casual', 'Formal'],
                'color_preferences': 'professional',
                'fit_importance': 0.30
            }
        ]
    
    def match(self, style_results, fit_results, color_results):
        """Match outfit to occasions"""
        scored_occasions = []
        
        for occasion in self.occasions:
            score = self._calculate_occasion_score(
                occasion,
                style_results,
                fit_results,
                color_results
            )
            
            scored_occasions.append({
                'name': occasion['name'],
                'score': round(score, 2),
                'formality': occasion['formality'],
                'recommendation': self._generate_recommendation(score)
            })
        
        # Sort by score
        scored_occasions.sort(key=lambda x: x['score'], reverse=True)
        
        return scored_occasions
    
    def _calculate_occasion_score(self, occasion, style, fit, color):
        """Calculate suitability score for an occasion"""
        score = 0
        
        # Style matching (40%)
        style_score = self._score_style_match(
            style['primary_style'],
            occasion['preferred_styles']
        )
        score += style_score * 0.40
        
        # Fit quality (30%)
        fit_score = fit['score']
        score += fit_score * 0.30
        
        # Color appropriateness (20%)
        color_score = self._score_color_match(
            color,
            occasion['color_preferences']
        )
        score += color_score * 0.20
        
        # Formality match (10%)
        formality_score = self._score_formality_match(
            style,
            occasion['formality']
        )
        score += formality_score * 0.10
        
        return min(100, max(0, score))
    
    def _score_style_match(self, outfit_style, preferred_styles):
        """Score how well the style matches"""
        if outfit_style in preferred_styles:
            return 100
        
        # Partial matches
        partial_matches = {
            'Formal': ['Business Casual'],
            'Business Casual': ['Formal', 'Casual'],
            'Casual': ['Business Casual', 'Streetwear'],
            'Sporty': ['Casual'],
            'Streetwear': ['Casual', 'Party/Evening'],
            'Party/Evening': ['Business Casual', 'Streetwear']
        }
        
        if outfit_style in partial_matches:
            for style in partial_matches[outfit_style]:
                if style in preferred_styles:
                    return 70
        
        return 40
    
    def _score_color_match(self, color_results, preference):
        """Score color appropriateness"""
        harmony_score = color_results['harmony_score']
        contrast = color_results['contrast_level']
        temperature = color_results['temperature']
        
        base_score = harmony_score * 0.6
        
        # Preference-based adjustments
        if preference == 'conservative':
            if contrast == 'Low':
                base_score += 20
            if temperature == 'Cool':
                base_score += 10
        
        elif preference == 'vibrant' or preference == 'bold':
            if contrast == 'High':
                base_score += 20
            if temperature == 'Warm':
                base_score += 10
        
        elif preference == 'elegant':
            if harmony_score > 80:
                base_score += 15
        
        elif preference == 'professional':
            if contrast in ['Low', 'Medium']:
                base_score += 15
        
        return min(100, base_score)
    
    def _score_formality_match(self, style_results, target_formality):
        """Score formality alignment"""
        # Estimate outfit formality
        formality_map = {
            'Formal': 90,
            'Business Casual': 70,
            'Casual': 40,
            'Sporty': 20,
            'Streetwear': 30,
            'Party/Evening': 75
        }
        
        outfit_formality = formality_map.get(style_results['primary_style'], 50)
        
        # Calculate deviation
        deviation = abs(outfit_formality - target_formality)
        
        # Score based on deviation
        if deviation <= 10:
            return 100
        elif deviation <= 20:
            return 85
        elif deviation <= 30:
            return 70
        else:
            return max(0, 100 - deviation)
    
    def _generate_recommendation(self, score):
        """Generate recommendation based on score"""
        if score >= 85:
            return "Excellent match! Perfect for this occasion."
        elif score >= 70:
            return "Great choice! Well-suited for this event."
        elif score >= 55:
            return "Good option. Should work well."
        elif score >= 40:
            return "Acceptable. Consider minor adjustments."
        else:
            return "Not ideal. Consider a different outfit."
