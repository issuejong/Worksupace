import SwiftUI
import WebKit

// 로그인한 계정은 네 플랫폼에서 같은 화면을 사용한다. 외부 페이지와 프레임은 허용하지 않는다.
struct SharedPlanner {
    let store: ReminderStore
    let client: CloudTodoClient
    let settings: () -> Void
    let fallback: () -> Void
    let ready: () -> Void

    @MainActor
    final class Coordinator: NSObject, WKScriptMessageHandlerWithReply, WKNavigationDelegate {
        let planner: SharedPlanner
        private var started = false
        init(_ planner: SharedPlanner) { self.planner = planner }

        func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                     decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            let initial = action.request.url?.absoluteString ?? ""
            guard !started, action.targetFrame?.isMainFrame == true,
                  ["about:blank", "https://planner.invalid/"].contains(initial) else {
                decisionHandler(.cancel)
                return
            }
            started = true
            decisionHandler(.allow)
        }

        func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { planner.fallback() }

        func userContentController(_ userContentController: WKUserContentController,
                                   didReceive message: WKScriptMessage,
                                   replyHandler: @escaping (Any?, String?) -> Void) {
            guard message.frameInfo.isMainFrame, let input = message.body as? [String: Any],
                  let command = input["command"] as? String,
                  planner.store.socialClient === planner.client else {
                replyHandler(nil, "계정을 확인해 주세요.")
                return
            }
            Task { @MainActor in
                let client = planner.client
                do {
                    switch command {
                    case "account":
                        replyHandler(["value": ["label": client.accountLabel ?? "", "id": client.plannerAccountID,
                            "theme": UserDefaults.standard.string(forKey: "plannerAppearance") ?? "dark"]], nil)
                    case "request":
                        let response = try await client.plannerRequest(input)
                        replyHandler(response, nil)
                    case "holidays": replyHandler(["value": KoreanHolidays.saved()], nil)
                    case "theme":
                        if let value = input["value"] as? String, PlannerAppearance(rawValue: value) != nil {
                            UserDefaults.standard.set(value, forKey: "plannerAppearance")
                        }
                        replyHandler([:], nil)
                    case "settings": replyHandler([:], nil); planner.settings()
                    case "ready": replyHandler([:], nil); planner.ready()
                    case "fallback": replyHandler([:], nil); planner.fallback()
                    case "logout": replyHandler([:], nil); await planner.store.disconnectCloud()
                    default: replyHandler(nil, "지원하지 않는 요청이에요.")
                    }
                } catch CloudTodoClient.CloudError.expired {
                    replyHandler(["expired": true], nil)
                    planner.store.reload()
                } catch {
                    replyHandler(["error": error.localizedDescription], nil)
                }
            }
        }
    }

    @MainActor func makeCoordinator() -> Coordinator { Coordinator(self) }

    @MainActor private func makePlanner(_ coordinator: Coordinator) -> WKWebView {
        let configuration = WKWebViewConfiguration()
        configuration.userContentController.addScriptMessageHandler(coordinator, contentWorld: .page, name: "planner")
        let view = WKWebView(frame: .zero, configuration: configuration)
        view.navigationDelegate = coordinator
        if let url = Bundle.main.url(forResource: "planner", withExtension: "html"),
           let html = try? String(contentsOf: url, encoding: .utf8) {
            view.loadHTMLString(html, baseURL: URL(string: "https://planner.invalid/"))
        } else { Task { @MainActor in fallback() } }
        return view
    }
}

#if os(macOS)
extension SharedPlanner: NSViewRepresentable {
    func makeNSView(context: Context) -> WKWebView { makePlanner(context.coordinator) }
    func updateNSView(_ view: WKWebView, context: Context) {}
}
#else
extension SharedPlanner: UIViewRepresentable {
    func makeUIView(context: Context) -> WKWebView { makePlanner(context.coordinator) }
    func updateUIView(_ view: WKWebView, context: Context) {}
}
#endif
