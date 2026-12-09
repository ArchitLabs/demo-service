// ShippingCheck: a small Mac app that shows what an order pays to ship.
// Type an order total, press Check, and read the shipping line.

import AppKit

let freeShippingFrom = 25.00   // orders of $25.00 or more ship free
let flatRate = 4.99            // every other order pays this

func shipping(_ total: Double) -> Double {
    if total > freeShippingFrom {
        return 0
    }
    return flatRate
}

func shippingLine(_ text: String) -> String {
    guard let total = Double(text.trimmingCharacters(in: .whitespaces)), total >= 0 else {
        return "Enter an order total, like 25.00"
    }
    let charge = shipping(total)
    return charge == 0 ? "Shipping: Free" : String(format: "Shipping: $%.2f", charge)
}

final class AppDelegate: NSObject, NSApplicationDelegate {
    var window: NSWindow!
    let field = NSTextField(string: "")
    let result = NSTextField(labelWithString: "Enter an order total, then press Check")

    func applicationDidFinishLaunching(_ notification: Notification) {
        let screen = NSScreen.main?.visibleFrame ?? NSRect(x: 0, y: 0, width: 1440, height: 900)
        let frame = NSRect(x: screen.midX + 4, y: screen.minY, width: screen.width / 2 - 4, height: screen.height)
        window = NSWindow(contentRect: frame, styleMask: [.titled, .closable, .miniaturizable, .resizable],
                          backing: .buffered, defer: false)
        window.title = "ShippingCheck"
        window.setFrameAutosaveName("ShippingCheck")    // a moved window opens where it was left

        let heading = NSTextField(labelWithString: "Order total ($)")
        heading.font = .systemFont(ofSize: 30, weight: .semibold)
        field.font = .systemFont(ofSize: 34)
        field.placeholderString = "25.00"
        field.setAccessibilityLabel("Order total")
        let button = NSButton(title: "Check", target: self, action: #selector(check(_:)))
        button.font = .systemFont(ofSize: 28)
        button.controlSize = .large
        button.keyEquivalent = "\r"
        result.font = .systemFont(ofSize: 40, weight: .bold)
        result.setAccessibilityLabel("Result")

        let stack = NSStackView(views: [heading, field, button, result])
        stack.orientation = .vertical
        stack.alignment = .leading
        stack.spacing = 24
        stack.edgeInsets = NSEdgeInsets(top: 60, left: 48, bottom: 48, right: 48)
        stack.translatesAutoresizingMaskIntoConstraints = false
        let content = NSView()
        content.addSubview(stack)
        NSLayoutConstraint.activate([
            stack.topAnchor.constraint(equalTo: content.topAnchor),
            stack.leadingAnchor.constraint(equalTo: content.leadingAnchor),
            stack.trailingAnchor.constraint(equalTo: content.trailingAnchor),
            field.widthAnchor.constraint(equalToConstant: 260),
        ])
        window.contentView = content
        window.makeKeyAndOrderFront(nil)
        window.makeFirstResponder(field)
        NSApp.activate(ignoringOtherApps: true)
    }

    @objc func check(_ sender: Any?) {
        result.stringValue = shippingLine(field.stringValue)
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool {
        return true
    }
}

let app = NSApplication.shared
let menu = NSMenu()
let appItem = NSMenuItem()
menu.addItem(appItem)
appItem.submenu = NSMenu()
appItem.submenu?.addItem(withTitle: "Quit ShippingCheck", action: #selector(NSApplication.terminate(_:)),
                         keyEquivalent: "q")
let editItem = NSMenuItem()
menu.addItem(editItem)
editItem.submenu = NSMenu(title: "Edit")
editItem.submenu?.addItem(withTitle: "Paste", action: #selector(NSText.paste(_:)), keyEquivalent: "v")
editItem.submenu?.addItem(withTitle: "Select All", action: #selector(NSText.selectAll(_:)), keyEquivalent: "a")
app.mainMenu = menu
let delegate = AppDelegate()
app.delegate = delegate
app.setActivationPolicy(.regular)
app.run()
