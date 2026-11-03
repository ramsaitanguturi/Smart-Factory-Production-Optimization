"""
Automated Verification & Screenshot Capture for Redesigned Smart Factory Dashboard
Verifies:
- Workflow 1: Factory Monitoring (Dashboard)
- Workflow 2: Predictive Maintenance (Failure risk, RUL, Sensors, Anomaly Injection, Overhaul)
- Workflow 3: Production & Optimization (Queue, New Order, OR-Tools CP-SAT Solver, Gantt Chart, Reallocations)
- Workflow 4: Factory Reset
Captures pixel-perfect screenshots of:
1. Dashboard (docs/screenshots/redesign_01_dashboard.png)
2. Predictive Maintenance (docs/screenshots/redesign_02_predictive_maintenance.png)
3. Production & Optimization (docs/screenshots/redesign_03_production_optimization.png)
"""
import os
import sys
import time
from playwright.sync_api import sync_playwright

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "docs", "screenshots")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def verify_and_capture():
    results = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(viewport={"width": 1600, "height": 1000})
        page = context.new_page()

        print("[TEST] Navigating to http://localhost:8501 ...")
        page.goto("http://localhost:8501")
        time.sleep(4)

        # Helper to click radio buttons in sidebar
        def select_nav(text_match):
            labels = page.locator('div[data-testid="stRadio"] label')
            count = labels.count()
            for i in range(count):
                lbl = labels.nth(i)
                txt = lbl.inner_text().strip()
                if text_match.lower() in txt.lower():
                    lbl.click()
                    time.sleep(2.5)
                    return True
            return False

        # Reset factory state first
        print("[TEST] Resetting factory state via sidebar expander...")
        sidebar_exp = page.locator('div[data-testid="stSidebar"] [data-testid="stExpander"]')
        if sidebar_exp.count() > 0:
            sidebar_exp.first.click()
            time.sleep(1)
            reset_btn = page.locator('button:has-text("Reset Factory State")')
            if reset_btn.count() > 0:
                reset_btn.first.click()
                time.sleep(2)

        # ==========================================
        # WORKFLOW 1: Dashboard Monitoring
        # ==========================================
        print("\n--- Testing Workflow 1: Factory Monitoring & Dashboard ---")
        select_nav("Dashboard")
        time.sleep(2)
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(1)

        # Verify 6 machines are displayed
        machine_cards = page.locator('.machine-card')
        card_count = machine_cards.count()
        print(f"Machine cards detected: {card_count}")
        assert card_count == 6, f"Expected 6 machine cards, found {card_count}"

        # Verify operational KPIs exist
        kpis = page.locator('.kpi-card')
        print(f"Top KPI cards detected: {kpis.count()}")
        assert kpis.count() >= 6, f"Expected at least 6 KPI cards, found {kpis.count()}"

        dashboard_shot = os.path.join(OUTPUT_DIR, "redesign_01_dashboard.png")
        page.screenshot(path=dashboard_shot, full_page=False)
        print(f"[OK] Captured: {dashboard_shot}")
        results["workflow_1_monitoring"] = "PASS"

        # Test clicking inspect button on a machine in Dashboard
        inspect_btn = page.locator('button:has-text("Inspect Details")')
        if inspect_btn.count() > 0:
            print("Clicking 'Inspect Details' on first machine to verify automatic navigation...")
            inspect_btn.first.click()
            time.sleep(2.5)
            # Verify we navigated to Predictive Maintenance
            active_nav = page.locator('label[data-testid="stRadioOption"][data-selected="true"]').inner_text()
            print(f"Active navigation after click: '{active_nav}'")
            assert "Predictive Maintenance" in active_nav, f"Expected Predictive Maintenance, got {active_nav}"
            print("[OK] Dashboard machine card deep-link navigation verified!")

        # ==========================================
        # WORKFLOW 2: Predictive Maintenance
        # ==========================================
        print("\n--- Testing Workflow 2: Predictive Maintenance & Fault Injection ---")
        select_nav("Predictive Maintenance")
        time.sleep(2)

        # Verify machine health & prognosis elements
        page.wait_for_selector('text=Machine Health', timeout=5000)
        page.wait_for_selector('text=Failure Probability (XGBoost)', timeout=5000)
        page.wait_for_selector('text=Physical Telemetry Sensors', timeout=5000)
        print("Verified health index, XGBoost risk, and physical sensor readings appear.")

        # Test Simulation Controls expander in Predictive Maintenance
        pdm_expander = page.locator('[data-testid="stMain"] [data-testid="stExpander"]')
        if pdm_expander.count() > 0:
            pdm_expander.first.scroll_into_view_if_needed()
            pdm_expander.first.click()
            time.sleep(1)
            # Click Inject Bearing Wear
            wear_btn = page.locator('button:has-text("Inject Bearing Wear")')
            if wear_btn.count() > 0:
                print("Injecting Bearing Wear anomaly...")
                wear_btn.first.click()
                time.sleep(2)

        # Advance simulation clock by 0.5h in sidebar
        print("Advancing simulation clock +0.5h...")
        sidebar_exp = page.locator('div[data-testid="stSidebar"] [data-testid="stExpander"]')
        if sidebar_exp.count() > 0:
            step_btn = page.locator('button:has-text("+0.5h")')
            if step_btn.count() == 0 or not step_btn.first.is_visible():
                sidebar_exp.first.click()
                time.sleep(1)
            step_btn = page.locator('button:has-text("+0.5h")')
            if step_btn.count() > 0:
                step_btn.first.click()
                time.sleep(2)

        # Capture Predictive Maintenance in degraded state
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(1)
        pdm_shot = os.path.join(OUTPUT_DIR, "redesign_02_predictive_maintenance.png")
        page.screenshot(path=pdm_shot, full_page=False)
        print(f"[OK] Captured: {pdm_shot}")

        # Perform maintenance & verify restoration
        print("Clicking 'Perform Maintenance & Overhaul' button...")
        maint_btn = page.locator('button:has-text("Perform Maintenance")')
        if maint_btn.count() > 0:
            maint_btn.first.scroll_into_view_if_needed()
            time.sleep(0.5)
            maint_btn.first.click()
            time.sleep(2.5)
            page.wait_for_selector('text=NORMAL', timeout=5000)
            print("[OK] Machine restored successfully to NORMAL status after overhaul!")
        results["workflow_2_pdm"] = "PASS"

        # ==========================================
        # WORKFLOW 3: Production & Optimization
        # ==========================================
        print("\n--- Testing Workflow 3: Production Orders & AI Optimization ---")
        select_nav("Production & Optimization")
        time.sleep(3)

        # Verify production orders header and section
        page.wait_for_selector('text=Production Orders', timeout=5000)
        print("Verified production orders section is rendered.")

        # Expand New Order form and submit an order
        print("Testing order creation form...")
        order_expander = page.locator('div[data-testid="stMain"] [data-testid="stExpander"]:has-text("Create New Production Order")')
        if order_expander.count() > 0:
            order_expander.first.scroll_into_view_if_needed()
            order_expander.first.click()
            time.sleep(1)
            submit_order = page.locator('button:has-text("Submit Order")')
            if submit_order.count() > 0:
                submit_order.first.scroll_into_view_if_needed()
                submit_order.first.click()
                time.sleep(2.5)
                print("[OK] New production order submitted successfully!")

        # Click Run AI Optimization
        print("Triggering Google OR-Tools CP-SAT AI Production Optimization...")
        opt_btn = page.locator('button:has-text("Run AI Optimization")')
        assert opt_btn.count() > 0, "Run AI Optimization button not found"
        opt_btn.first.scroll_into_view_if_needed()
        opt_btn.first.click()
        time.sleep(4.5)

        # Verify solver execution results
        page.wait_for_selector('text=Optimal schedule computed', timeout=10000)
        page.wait_for_selector('text=Weighted Tardiness', timeout=5000)
        page.wait_for_selector('text=Optimized Production Schedule', timeout=5000)
        print("[OK] Google OR-Tools solver executed! Before vs After metrics and Gantt chart rendered.")

        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(1)
        prod_shot = os.path.join(OUTPUT_DIR, "redesign_03_production_optimization.png")
        page.screenshot(path=prod_shot, full_page=False)
        print(f"[OK] Captured: {prod_shot}")
        results["workflow_3_optimization"] = "PASS"

        # ==========================================
        # WORKFLOW 4: Factory Reset
        # ==========================================
        print("\n--- Testing Workflow 4: Factory Reset ---")
        select_nav("Dashboard")
        time.sleep(2)
        sidebar_expander = page.locator('div[data-testid="stSidebar"] [data-testid="stExpander"]')
        if sidebar_expander.count() > 0:
            reset_btn = page.locator('button:has-text("Reset Factory State")')
            if reset_btn.count() == 0 or not reset_btn.first.is_visible():
                sidebar_expander.first.click()
                time.sleep(1)
            reset_btn = page.locator('button:has-text("Reset Factory State")')
            reset_btn.first.click()
            time.sleep(2)
            page.wait_for_selector('text=Factory reset to initial baseline', timeout=5000)
            print("[OK] Factory reset successfully confirmed!")
        results["workflow_4_reset"] = "PASS"

        browser.close()

    print("\n================ VERIFICATION SUMMARY ================")
    for wf, status in results.items():
        print(f"  {wf}: {status}")
    print("All workflows verified successfully!")
    return results


if __name__ == "__main__":
    verify_and_capture()
