#!/usr/bin/env python3
"""
Code Generator - Generate code using templates and patterns
"""

import os
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
import jinja2

class CodeGenerator:
    """Generates code using templates and existing patterns."""
    
    def __init__(self, template_dir: str = "templates"):
        self.logger = logging.getLogger(__name__)
        self.template_dir = Path(template_dir)
        
        # Initialize Jinja2 environment
        self.jinja_env = jinja2.Environment(
            loader=jinja2.FileSystemLoader(str(self.template_dir)),
            autoescape=False
        )
        
        # Code templates
        self.templates = {
            'python': {
                'class': self._get_python_class_template(),
                'function': self._get_python_function_template(),
                'test': self._get_python_test_template(),
                'api': self._get_python_api_template()
            },
            'javascript': {
                'class': self._get_js_class_template(),
                'function': self._get_js_function_template(),
                'test': self._get_js_test_template(),
                'api': self._get_js_api_template()
            },
            'java': {
                'class': self._get_java_class_template(),
                'method': self._get_java_method_template(),
                'test': self._get_java_test_template()
            }
        }
    
    def generate_code(self, language: str, template_type: str, context: Dict[str, Any]) -> str:
        """Generate code using specified template."""
        try:
            if language not in self.templates:
                raise ValueError(f"Unsupported language: {language}")
            
            if template_type not in self.templates[language]:
                raise ValueError(f"Unsupported template type: {template_type}")
            
            template_content = self.templates[language][template_type]
            template = jinja2.Template(template_content)
            
            return template.render(**context)
            
        except Exception as e:
            self.logger.error(f"Failed to generate code: {e}")
            return ""
    
    def _get_python_class_template(self) -> str:
        """Python class template."""
        return '''#!/usr/bin/env python3
"""
{{ description }}
"""

import logging
{% for import in imports -%}
{{ import }}
{% endfor %}

class {{ class_name }}:
    """{{ class_description }}"""
    
    def __init__(self{% if init_params %}, {{ init_params }}{% endif %}):
        """Initialize {{ class_name }}."""
        self.logger = logging.getLogger(__name__)
        {% for param in init_assignments -%}
        {{ param }}
        {% endfor %}
    
    {% for method in methods -%}
    def {{ method.name }}(self{% if method.params %}, {{ method.params }}{% endif %}){% if method.return_type %} -> {{ method.return_type }}{% endif %}:
        """{{ method.description }}"""
        {% if method.body -%}
        {{ method.body | indent(8) }}
        {% else -%}
        # TODO: Implement {{ method.name }}
        pass
        {% endif %}
    
    {% endfor %}
'''
    
    def _get_python_function_template(self) -> str:
        """Python function template."""
        return '''def {{ function_name }}({{ params }}){% if return_type %} -> {{ return_type }}{% endif %}:
    """{{ description }}
    
    {% if param_docs -%}
    Args:
    {% for param_doc in param_docs -%}
        {{ param_doc }}
    {% endfor %}
    {% endif -%}
    
    {% if return_doc -%}
    Returns:
        {{ return_doc }}
    {% endif -%}
    """
    {% if body -%}
    {{ body | indent(4) }}
    {% else -%}
    # TODO: Implement {{ function_name }}
    pass
    {% endif %}
'''
    
    def _get_python_test_template(self) -> str:
        """Python test template."""
        return '''#!/usr/bin/env python3
"""
Tests for {{ module_name }}
"""

import unittest
import pytest
{% for import in imports -%}
{{ import }}
{% endfor %}

class Test{{ class_name }}(unittest.TestCase):
    """Test cases for {{ class_name }}."""
    
    def setUp(self):
        """Set up test fixtures."""
        {% if setup_code -%}
        {{ setup_code | indent(8) }}
        {% else -%}
        # TODO: Add test setup
        pass
        {% endif %}
    
    {% for test in test_methods -%}
    def test_{{ test.name }}(self):
        """Test {{ test.description }}."""
        {% if test.body -%}
        {{ test.body | indent(8) }}
        {% else -%}
        # TODO: Implement test
        self.fail("Test not implemented")
        {% endif %}
    
    {% endfor %}

if __name__ == "__main__":
    unittest.main()
'''
    
    def _get_python_api_template(self) -> str:
        """Python API endpoint template."""
        return '''#!/usr/bin/env python3
"""
{{ description }}
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
{% for import in imports -%}
{{ import }}
{% endfor %}

router = APIRouter(prefix="/{{ prefix }}", tags=["{{ tags | join('", "') }}"])

{% for model in models -%}
class {{ model.name }}(BaseModel):
    """{{ model.description }}"""
    {% for field in model.fields -%}
    {{ field.name }}: {{ field.type }}{% if field.description %} = Field(description="{{ field.description }}"){% endif %}
    {% endfor %}

{% endfor %}

{% for endpoint in endpoints -%}
@router.{{ endpoint.method }}("{{ endpoint.path }}")
async def {{ endpoint.function_name }}({{ endpoint.params }}){% if endpoint.response_model %} -> {{ endpoint.response_model }}{% endif %}:
    """{{ endpoint.description }}"""
    try:
        {% if endpoint.body -%}
        {{ endpoint.body | indent(8) }}
        {% else -%}
        # TODO: Implement {{ endpoint.function_name }}
        raise HTTPException(status_code=501, detail="Not implemented")
        {% endif %}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

{% endfor %}
'''
    
    def _get_js_class_template(self) -> str:
        """JavaScript class template."""
        return '''/**
 * {{ description }}
 */

{% for import in imports -%}
{{ import }}
{% endfor %}

class {{ class_name }} {
    /**
     * Initialize {{ class_name }}
     * @param {{ init_params | join(', ') }}
     */
    constructor({{ constructor_params }}) {
        {% for assignment in init_assignments -%}
        {{ assignment }}
        {% endfor %}
    }
    
    {% for method in methods -%}
    /**
     * {{ method.description }}
     * {% if method.params -%}
     * @param {{ method.params | join(', ') }}
     * {% endif -%}
     * {% if method.returns -%}
     * @returns {{ method.returns }}
     * {% endif -%}
     */
    {{ method.name }}({{ method.signature }}) {
        {% if method.body -%}
        {{ method.body | indent(8) }}
        {% else -%}
        // TODO: Implement {{ method.name }}
        throw new Error('Not implemented');
        {% endif %}
    }
    
    {% endfor %}
}

export default {{ class_name }};
'''
    
    def _get_js_function_template(self) -> str:
        """JavaScript function template."""
        return '''/**
 * {{ description }}
 * {% if params -%}
 * @param {{ params | join(', ') }}
 * {% endif -%}
 * {% if returns -%}
 * @returns {{ returns }}
 * {% endif -%}
 */
{% if async %}async {% endif %}function {{ function_name }}({{ signature }}) {
    {% if body -%}
    {{ body | indent(4) }}
    {% else -%}
    // TODO: Implement {{ function_name }}
    throw new Error('Not implemented');
    {% endif %}
}

export { {{ function_name }} };
'''
    
    def _get_js_test_template(self) -> str:
        """JavaScript test template."""
        return '''/**
 * Tests for {{ module_name }}
 */

import { describe, it, expect, beforeEach } from 'jest';
{% for import in imports -%}
{{ import }}
{% endfor %}

describe('{{ class_name }}', () => {
    let {{ instance_name }};
    
    beforeEach(() => {
        {% if setup_code -%}
        {{ setup_code | indent(8) }}
        {% else -%}
        // TODO: Add test setup
        {% endif %}
    });
    
    {% for test in test_methods -%}
    it('{{ test.description }}', {% if test.async %}async {% endif %}() => {
        {% if test.body -%}
        {{ test.body | indent(8) }}
        {% else -%}
        // TODO: Implement test
        expect(true).toBe(false); // Fail until implemented
        {% endif %}
    });
    
    {% endfor %}
});
'''
    
    def _get_js_api_template(self) -> str:
        """JavaScript API template."""
        return '''/**
 * {{ description }}
 */

import express from 'express';
{% for import in imports -%}
{{ import }}
{% endfor %}

const router = express.Router();

{% for endpoint in endpoints -%}
/**
 * {{ endpoint.description }}
 */
router.{{ endpoint.method }}('{{ endpoint.path }}', async (req, res) => {
    try {
        {% if endpoint.body -%}
        {{ endpoint.body | indent(8) }}
        {% else -%}
        // TODO: Implement {{ endpoint.path }}
        res.status(501).json({ error: 'Not implemented' });
        {% endif %}
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

{% endfor %}

export default router;
'''
    
    def _get_java_class_template(self) -> str:
        """Java class template."""
        return '''package {{ package }};

{% for import in imports -%}
import {{ import }};
{% endfor %}

/**
 * {{ description }}
 */
public class {{ class_name }} {
    private static final Logger logger = LoggerFactory.getLogger({{ class_name }}.class);
    
    {% for field in fields -%}
    private {{ field.type }} {{ field.name }};
    {% endfor %}
    
    /**
     * Constructor for {{ class_name }}
     * @param {{ constructor_params | join(', ') }}
     */
    public {{ class_name }}({{ constructor_signature }}) {
        {% for assignment in init_assignments -%}
        {{ assignment }}
        {% endfor %}
    }
    
    {% for method in methods -%}
    /**
     * {{ method.description }}
     * {% if method.params -%}
     * @param {{ method.params | join(', ') }}
     * {% endif -%}
     * {% if method.returns -%}
     * @return {{ method.returns }}
     * {% endif -%}
     */
    public {{ method.return_type }} {{ method.name }}({{ method.signature }}) {
        {% if method.body -%}
        {{ method.body | indent(8) }}
        {% else -%}
        // TODO: Implement {{ method.name }}
        throw new UnsupportedOperationException("Not implemented");
        {% endif %}
    }
    
    {% endfor %}
}
'''
    
    def _get_java_method_template(self) -> str:
        """Java method template."""
        return '''/**
 * {{ description }}
 * {% if params -%}
 * @param {{ params | join(', ') }}
 * {% endif -%}
 * {% if returns -%}
 * @return {{ returns }}
 * {% endif -%}
 */
public {{ return_type }} {{ method_name }}({{ signature }}) {
    {% if body -%}
    {{ body | indent(4) }}
    {% else -%}
    // TODO: Implement {{ method_name }}
    throw new UnsupportedOperationException("Not implemented");
    {% endif %}
}
'''
    
    def _get_java_test_template(self) -> str:
        """Java test template."""
        return '''package {{ package }};

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.BeforeEach;
import static org.junit.jupiter.api.Assertions.*;
{% for import in imports -%}
import {{ import }};
{% endfor %}

/**
 * Tests for {{ class_name }}
 */
class {{ class_name }}Test {
    
    private {{ class_name }} {{ instance_name }};
    
    @BeforeEach
    void setUp() {
        {% if setup_code -%}
        {{ setup_code | indent(8) }}
        {% else -%}
        // TODO: Add test setup
        {% endif %}
    }
    
    {% for test in test_methods -%}
    @Test
    void test{{ test.name | title }}() {
        {% if test.body -%}
        {{ test.body | indent(8) }}
        {% else -%}
        // TODO: Implement test
        fail("Test not implemented");
        {% endif %}
    }
    
    {% endfor %}
}
'''
