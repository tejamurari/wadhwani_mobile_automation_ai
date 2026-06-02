"""
XPath selectors for Wadhwani Business Queries page elements.

This module contains all XPath expressions used in the Business Queries page object
for better maintainability and reusability.
"""


class BusinessQueriesXPaths:
    """XPath selectors for Business Queries page elements."""
    
    # Main textbox and submit button (home page)
    TEXTBOX_XPATH = '//*[@id="app__layout__inner_content"]/div[2]/div[3]/div/div[2]/textarea'
    SUBMIT_BUTTON_XPATH = "//*[@id='app__layout__inner_content']/div[2]/div[3]/div/div[2]/div/button"
    
    # Chat page textbox and submit button (follow-up questions)
    CHAT_TEXTBOX = "//*[@id='app__layout__inner_content']/div/div/div[4]/div/div[2]/textarea"
    CHAT_SUBMIT_BUTTON = "//*[@id='app__layout__inner_content']/div/div/div[4]/div/div[2]/div/button"
    
    # Response containers
    res_xpath = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[2]/div/div/div/div"
    FOLLOWUP_RESPONSE_CONTAINER = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[2]/div/div/div/div"
    MAIN_RESPONSE_BLOCK = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[2]/div/div/div/div"
    OLD_RESPONSE_BLOCK = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[2]"
    
    # Related questions
    related_xpath = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[3]"
    RELATED_QUESTIONS_SECTION = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[3]"
    RELATED_QUESTION_BUTTON = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[3]//button"
    
    # Branch button
    BRANCH_BUTTON = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[4]/div/div/div/div/button"
    
    # Action Plan
    ACTION_PLAN_RESPONSE = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[4]/div/div"
    
    # Explore button and response
    EXPLORE_BUTTON = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[4]/div/div/div/div/div[2]/div/div[1]/div/div[2]/button"
    EXPLORE_RESPONSE = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[2]/div/div/div/div"
    
    # Top tab
    TOP_TAB = "//*[@id='app__layout__inner_content']/div/div/div[1]//div[contains(@class,'tab') or contains(@class,'Tab')]"

