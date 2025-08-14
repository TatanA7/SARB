import re
import logging
from typing import List, Dict, Tuple
import spacy
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.tag import pos_tag
from nltk.chunk import ne_chunk
from models.response_models import Person

logger = logging.getLogger(__name__)

class NameExtractor:
    """Clase para extraer nombres de personas de texto usando ML"""
    
    def __init__(self):
        self.nlp = None
        self._initialize_nlp()
        self._download_nltk_data()
        
        # Patrones comunes para nombres
        self.name_patterns = [
            r'\b[A-Z][a-z]+ [A-Z][a-z]+\b',  # Nombre Apellido
            r'\b[A-Z][a-z]+ [A-Z][a-z]+ [A-Z][a-z]+\b',  # Nombre Apellido1 Apellido2
            r'\b[A-Z][a-z]+ [A-Z]\. [A-Z][a-z]+\b',  # Nombre I. Apellido
        ]
        
        # Palabras que no son nombres
        self.exclude_words = {
            'el', 'la', 'los', 'las', 'un', 'una', 'unos', 'unas',
            'y', 'o', 'pero', 'si', 'no', 'que', 'cual', 'quien',
            'donde', 'cuando', 'como', 'por', 'para', 'con', 'sin',
            'sobre', 'entre', 'detras', 'delante', 'encima', 'debajo',
            'muy', 'mas', 'menos', 'bien', 'mal', 'bueno', 'malo',
            'grande', 'pequeño', 'nuevo', 'viejo', 'joven', 'mayor',
            'señor', 'señora', 'doctor', 'profesor', 'ingeniero',
            'licenciado', 'maestro', 'director', 'presidente',
            'gerente', 'coordinador', 'supervisor', 'asistente','AL TRABAJADOR','trabajadora'
        }
    
    def _initialize_nlp(self):
        """Inicializa spaCy con el modelo en español"""
        try:
            # Intentar cargar modelo en español
            self.nlp = spacy.load("es_core_news_sm")
            logger.info("Modelo spaCy en español cargado exitosamente")
        except OSError:
            try:
                # Fallback al modelo en inglés
                self.nlp = spacy.load("en_core_web_sm")
                logger.info("Modelo spaCy en inglés cargado (fallback)")
            except OSError:
                logger.warning("No se pudo cargar modelo spaCy, usando solo NLTK")
                self.nlp = None
    
    def _download_nltk_data(self):
        """Descarga los datos necesarios para NLTK"""
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
        
        try:
            nltk.data.find('taggers/averaged_perceptron_tagger')
        except LookupError:
            nltk.download('averaged_perceptron_tagger')
        
        try:
            nltk.data.find('chunkers/maxent_ne_chunker')
        except LookupError:
            nltk.download('maxent_ne_chunker')
        
        try:
            nltk.data.find('corpora/words')
        except LookupError:
            nltk.download('words')
    
    def extract_names(self, text: str) -> List[Person]:
        """
        Extrae nombres de personas del texto usando múltiples métodos
        
        Args:
            text: Texto a analizar
        
        Returns:
            List[Person]: Lista de personas encontradas
        """
        if not text or len(text.strip()) == 0:
            return []
        
        # Limpiar y normalizar texto
        cleaned_text = self._clean_text(text)
        
        # Extraer nombres usando diferentes métodos
        names_spacy = self._extract_with_spacy(cleaned_text) if self.nlp else []
        names_nltk = self._extract_with_nltk(cleaned_text)
        names_patterns = self._extract_with_patterns(cleaned_text)
        
        # Combinar y deduplicar resultados
        all_names = self._combine_and_deduplicate(
            names_spacy, names_nltk, names_patterns
        )
        
        # Filtrar y validar nombres
        valid_names = self._filter_valid_names(all_names, cleaned_text)
        
        logger.info(f"Extraídos {len(valid_names)} nombres válidos")
        return valid_names
    
    def _clean_text(self, text: str) -> str:
        """Limpia y normaliza el texto"""
        # Remover caracteres especiales pero mantener espacios
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-]', ' ', text)
        # Normalizar espacios
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def _extract_with_spacy(self, text: str) -> List[Tuple[str, float]]:
        """Extrae nombres usando spaCy"""
        names = []
        try:
            doc = self.nlp(text)
            
            for ent in doc.ents:
                if ent.label_ in ['PERSON', 'PER']:
                    name = ent.text.strip()
                    if len(name) > 2 and self._is_valid_name(name):
                        # Calcular confianza basada en la longitud y formato
                        confidence = min(0.9, 0.5 + (len(name.split()) * 0.1))
                        names.append((name, confidence))
                        
        except Exception as e:
            logger.error(f"Error en extracción spaCy: {str(e)}")
        
        return names
    
    def _extract_with_nltk(self, text: str) -> List[Tuple[str, float]]:
        """Extrae nombres usando NLTK"""
        names = []
        try:
            # Tokenizar por oraciones
            sentences = sent_tokenize(text)
            
            for sentence in sentences:
                # Tokenizar y etiquetar
                tokens = word_tokenize(sentence)
                tagged = pos_tag(tokens)
                
                # Extraer entidades nombradas
                entities = ne_chunk(tagged)
                
                for subtree in entities:
                    if hasattr(subtree, 'label') and subtree.label() == 'PERSON':
                        name = ' '.join([leaf[0] for leaf in subtree.leaves()])
                        if len(name) > 2 and self._is_valid_name(name):
                            confidence = min(0.8, 0.4 + (len(name.split()) * 0.1))
                            names.append((name, confidence))
                            
        except Exception as e:
            logger.error(f"Error en extracción NLTK: {str(e)}")
        
        return names
    
    def _extract_with_patterns(self, text: str) -> List[Tuple[str, float]]:
        """Extrae nombres usando patrones regex"""
        names = []
        
        for pattern in self.name_patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                name = match.group().strip()
                if self._is_valid_name(name):
                    # Confianza más baja para patrones
                    confidence = min(0.7, 0.3 + (len(name.split()) * 0.1))
                    names.append((name, confidence))
        
        return names
    
    def _is_valid_name(self, name: str) -> bool:
        """Valida si un nombre es válido"""
        if not name or len(name) < 3:
            return False
        
        # Verificar que no contenga palabras excluidas
        words = name.lower().split()
        for word in words:
            if word in self.exclude_words:
                return False
        
        # Verificar que tenga al menos una palabra con mayúscula inicial
        if not re.search(r'\b[A-Z]', name):
            return False
        
        # Verificar que no sea solo números o caracteres especiales
        if re.match(r'^[0-9\s\-\.]+$', name):
            return False
        
        return True
    
    def _combine_and_deduplicate(self, *name_lists) -> List[Tuple[str, float]]:
        """Combina y deduplica nombres de diferentes métodos"""
        all_names = []
        for name_list in name_lists:
            all_names.extend(name_list)
        
        # Agrupar por nombre similar
        name_groups = {}
        for name, confidence in all_names:
            normalized_name = self._normalize_name(name)
            if normalized_name not in name_groups:
                name_groups[normalized_name] = []
            name_groups[normalized_name].append((name, confidence))
        
        # Seleccionar el mejor nombre de cada grupo
        deduplicated = []
        for normalized_name, group in name_groups.items():
            # Ordenar por confianza y longitud
            group.sort(key=lambda x: (x[1], len(x[0])), reverse=True)
            best_name, best_confidence = group[0]
            
            # Aumentar confianza si aparece en múltiples métodos
            if len(group) > 1:
                best_confidence = min(0.95, best_confidence + 0.1)
            
            deduplicated.append((best_name, best_confidence))
        
        return deduplicated
    
    def _normalize_name(self, name: str) -> str:
        """Normaliza un nombre para comparación"""
        # Remover espacios extra y convertir a minúsculas
        normalized = ' '.join(name.lower().split())
        # Remover caracteres especiales
        normalized = re.sub(r'[^\w\s]', '', normalized)
        return normalized
    
    def _filter_valid_names(self, names: List[Tuple[str, float]], text: str) -> List[Person]:
        """Filtra nombres válidos y crea objetos Person"""
        valid_persons = []
        
        for name, confidence in names:
            # Buscar contexto alrededor del nombre
            context = self._find_context(name, text)
            
            person = Person(
                name=name,
                confidence=confidence,
                context=context
            )
            valid_persons.append(person)
        
        # Ordenar por confianza
        valid_persons.sort(key=lambda x: x.confidence, reverse=True)
        
        return valid_persons
    
    def _find_context(self, name: str, text: str) -> str:
        """Encuentra el contexto alrededor de un nombre"""
        try:
            # Buscar el nombre en el texto
            pattern = re.escape(name)
            match = re.search(pattern, text, re.IGNORECASE)
            
            if match:
                start = max(0, match.start() - 100)
                end = min(len(text), match.end() + 100)
                context = text[start:end].strip()
                
                # Limpiar contexto
                context = re.sub(r'\s+', ' ', context)
                if len(context) > 200:
                    context = context[:200] + "..."
                
                return context
            
        except Exception as e:
            logger.error(f"Error buscando contexto para {name}: {str(e)}")
        
        return None 