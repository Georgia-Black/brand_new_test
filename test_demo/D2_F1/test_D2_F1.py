import allure_pytest
import pytest
from test_demo.common.image_match_utils import match_template_with_saved_screenshot
import uiautomator2 as u2

@pytest.fixture
def D2_F1_FM_AM(self):
    match_template_with_saved_screenshot()