
const currentUrl = window.location.href;
const siteUrl = "https://haozhangcn.com"; 
let updatedUrl = currentUrl.replace("https://haozhangcn.com", "");
if (currentUrl.length == updatedUrl.length && currentUrl.startsWith("http://127.0.0.1")) {
  const otherSiteUrl = siteUrl.replace("localhost", "127.0.0.1");
  updatedUrl = currentUrl.replace(otherSiteUrl + "", "");
}
if ("".length > 0) {
  updatedUrl = updatedUrl.replace("/", "");
}
// get the ninja-keys element
const ninja = document.querySelector('ninja-keys');

// add the home and posts menu items
ninja.data = [{
    id: "nav-about",
    title: "about",
    section: "Navigation menu",
    handler: () => {
      window.location.href = "/";
    },
  },{id: "nav-publications",
          title: "publications",
          description: "Peer-reviewed research on spectrum intelligence, wireless communications, signal processing, and foundation models.",
          section: "Navigation menu",
          handler: () => {
            window.location.href = "/publications/";
          },
        },{id: "nav-projects",
          title: "projects",
          description: "Research projects in spectrum intelligence, signal processing, and trustworthy AI.",
          section: "Navigation menu",
          handler: () => {
            window.location.href = "/projects/";
          },
        },{id: "nav-academic-service",
          title: "Academic Service",
          description: "Professional memberships, peer review, conference service, awards, and honors.",
          section: "Navigation menu",
          handler: () => {
            window.location.href = "/services/";
          },
        },{id: "news-i-was-awarded-the-chinese-government-scholarship-by-the-chinese-scholarship-council-csc",
          title: 'I was awarded the Chinese Government Scholarship by the Chinese Scholarship Council (CSC)....',
          description: "",
          section: "News",},{id: "news-automatic-soil-desiccation-crack-recognition-using-deep-learning-was-selected-as-the-insightful-paper-on-artificial-intelligence-and-statistics-in-geotechnics-published-in-the-decade-2013-2023",
          title: '“Automatic Soil Desiccation Crack Recognition Using Deep Learning” was selected as the insightful...',
          description: "",
          section: "News",handler: () => {
              window.location.href = "/news/en-us/20231027_geotech/";
            },},{id: "news-i-am-now-in-singpore-and-i-will-work-in-assoc-prof-chau-yuen-s-group-in-nanyang-technological-university-as-a-visiting-ph-d-student-in-year-2024",
          title: 'I am now in Singpore, and I will work in Assoc Prof Chau...',
          description: "",
          section: "News",},{id: "news-our-paper-breathing-phenomenon-of-soil-desiccation-cracking-field-monitoring-and-insights-is-accepted-by-journal-of-geophysical-research-earth-surface",
          title: 'Our paper “Breathing Phenomenon of Soil Desiccation Cracking: Field Monitoring and Insights” is...',
          description: "",
          section: "News",},{id: "news-our-paper-sswsrnet-a-semi-supervised-few-shot-learning-framework-for-wireless-signal-recognition-is-accpeted-by-ieee-transactions-on-communications",
          title: 'Our paper “SSwsrNet: A Semi-Supervised Few-Shot Learning Framework for Wireless Signal Recognition” is...',
          description: "",
          section: "News",},{id: "news-a-paper-was-accepted-at-the-workshop-on-explainable-artificial-intelligence-xai-at-ijcai-2024",
          title: 'A paper was accepted at the Workshop on Explainable Artificial Intelligence (XAI) at...',
          description: "",
          section: "News",handler: () => {
              window.location.href = "/news/en-us/20240604_ijcai24/";
            },},{id: "news-our-paper-breathing-phenomenon-of-soil-desiccation-cracking-field-monitoring-and-insights-is-reported-by-eos-editors-highlights-in-eos-website-and-wechat",
          title: 'Our paper “Breathing Phenomenon of Soil Desiccation Cracking: Field Monitoring and Insights” is...',
          description: "",
          section: "News",},{id: "news-our-paper-soil-desiccation-crack-recognition-new-paradigm-and-field-application-is-accpeted-by-journal-of-geophysical-research-machine-learning-and-computation",
          title: 'Our paper “Soil Desiccation Crack Recognition: New Paradigm and Field Application” is accpeted...',
          description: "",
          section: "News",},{id: "news-our-paper-fsos-amc-few-shot-open-set-learning-for-automatic-modulation-classification-is-accepted-by-16th-international-conference-on-wireless-communications-and-signal-processing-wcsp-2024",
          title: 'Our paper “FSOS-AMC: Few-Shot Open-Set Learning for Automatic Modulation Classification” is accepted by...',
          description: "",
          section: "News",},{id: "news-our-paper-when-geoscience-meets-foundation-models-towards-general-geoscience-artificial-intelligence-system-is-accepted-by-ieee-geoscience-and-remote-sensing-magazine",
          title: '🎉🎉🎉Our paper “When Geoscience Meets Foundation Models: Towards General Geoscience Artificial Intelligence System”...',
          description: "",
          section: "News",},{id: "news-our-paper-xgeos-ai-an-interpretable-learning-framework-for-deciphering-geoscience-is-accepted-by-environmental-earth-sciences",
          title: '🎉🎉🎉Our paper “XGeoS-AI: An Interpretable Learning Framework for Deciphering Geoscience” is accepted by...',
          description: "",
          section: "News",},{id: "news-our-paper-fsos-amc-few-shot-open-set-learning-for-automatic-modulation-classification-over-multipath-fading-channels-is-accepted-by-ieee-internet-of-things-journal",
          title: 'Our paper “FSOS-AMC: Few-Shot Open-Set Learning for Automatic Modulation Classification Over Multipath Fading...',
          description: "",
          section: "News",},{id: "news-i-have-successfully-completed-my-phd-dissertation-defense",
          title: '🎉🎉🎉 I have successfully completed my PhD dissertation defense!',
          description: "",
          section: "News",},{id: "news-our-paper-revolution-of-wireless-signal-recognition-for-6g-recent-advances-challenges-and-future-directions-is-accepted-by-ieee-communications-surveys-amp-amp-tutorials",
          title: '🎉🎉🎉Our paper “Revolution of Wireless Signal Recognition for 6G: Recent Advances, Challenges and...',
          description: "",
          section: "News",},{id: "news-our-paper-a-federated-learning-based-lightweight-network-with-zero-trust-for-uav-authentication-is-accepted-by-ieee-transactions-on-information-forensics-and-security",
          title: '🎉🎉🎉Our paper “A Federated Learning-based Lightweight Network with Zero Trust for UAV Authentication”...',
          description: "",
          section: "News",},{id: "news-three-papers-are-accepted-by-ieee-globecom-2025",
          title: '🎉🎉🎉 Three papers are accepted by IEEE Globecom 2025.',
          description: "",
          section: "News",},{id: "news-one-paper-is-accepted-by-ieee-transactions-on-vehicular-technology",
          title: '🎉🎉🎉 One paper is accepted by IEEE Transactions on Vehicular Technology.',
          description: "",
          section: "News",},{id: "news-three-papers-are-accepted-by-ucom-2025",
          title: '🎉🎉🎉 Three papers are accepted by Ucom 2025.',
          description: "",
          section: "News",},{id: "news-our-paper-spectrum-cognition-semantic-situation-for-next-generation-spectrum-management-is-accepted-by-ieee-network",
          title: '🎉🎉🎉 Our paper “Spectrum Cognition: Semantic Situation for Next-Generation Spectrum Management” is accepted...',
          description: "",
          section: "News",},{id: "news-our-paper-distributed-multi-task-learning-for-joint-wireless-signal-enhancement-and-recognition-is-accepted-by-ieee-transactions-on-cognitive-communications-and-networking",
          title: '🎉🎉🎉 Our paper “Distributed Multi-Task Learning for Joint Wireless Signal Enhancement and Recognition”...',
          description: "",
          section: "News",},{id: "news-our-paper-spectrumfm-a-foundation-model-for-intelligent-spectrum-management-is-accepted-by-ieee-journal-on-selected-areas-in-communications",
          title: '🎉🎉🎉 Our paper “SpectrumFM: A Foundation Model for Intelligent Spectrum Management” is accepted...',
          description: "",
          section: "News",},{id: "news-i-was-awarded-excellent-doctoral-dissertation-award-of-china-electronics-education-society-cese-for-my-dissertation-intelligent-wireless-signal-recognition-method-in-complex-electromagnetic-environment",
          title: '🎉🎉🎉 I was awarded “Excellent Doctoral Dissertation Award of China Electronics Education Society...',
          description: "",
          section: "News",},{id: "news-my-homepage-has-been-rebuilt-to-support-both-english-and-chinese",
          title: '🎉🎉🎉 My homepage has been rebuilt to support both English and Chinese.',
          description: "",
          section: "News",},{id: "news-our-paper-drying-induces-mars-intermediate-sized-cracks-new-evidence-and-insight-from-geometrical-quantification-has-been-accepted-by-icarus",
          title: '🎉🎉🎉 Our paper “Drying induces Mars intermediate-sized cracks: New evidence and insight from...',
          description: "",
          section: "News",},{id: "news-our-paper-revolution-of-wireless-signal-recognition-for-6g-recent-advances-challenges-and-future-directions-has-been-listed-as-an-esi-highly-cited-paper",
          title: '🎉🎉🎉 Our paper “Revolution of Wireless Signal Recognition for 6G: Recent Advances, Challenges...',
          description: "",
          section: "News",},{id: "projects-few-sample-modulation-identification-under-high-dynamic-environment",
          title: 'Few Sample Modulation Identification under High Dynamic Environment',
          description: "Postgraduate Research &amp; Practice Innovation Program of Jiangsu Province",
          section: "Projects",handler: () => {
              window.location.href = "/projects/en-us/fsamc/";
            },},{id: "projects-research-on-lightweight-convolutional-neural-networks",
          title: 'Research on Lightweight Convolutional Neural Networks',
          description: "Innovation Fund for Graduate of Nanchang University",
          section: "Projects",handler: () => {
              window.location.href = "/projects/en-us/lightcnn_ncu/";
            },},{id: "projects-research-on-comprehensive-mechanical-performance-of-coral-concrete-foundation-island-and-reef-wind-turbines-based-on-interpretable-deep-learning",
          title: 'Research on Comprehensive Mechanical Performance of Coral Concrete Foundation Island and Reef Wind...',
          description: "Interdisciplinary Innovation Fund for Doctoral Students of NUAA",
          section: "Projects",handler: () => {
              window.location.href = "/projects/en-us/xai_nuaa/";
            },},{
        id: 'social-email',
        title: 'Send an email',
        section: 'Socials',
        handler: () => {
          window.open("mailto:", "_blank");
        },
      },{
        id: 'social-inspire',
        title: 'Inspire HEP',
        section: 'Socials',
        handler: () => {
          window.open("https://inspirehep.net/authors/", "_blank");
        },
      },{
        id: 'social-rss',
        title: 'RSS Feed',
        section: 'Socials',
        handler: () => {
          window.open("/feed.xml", "_blank");
        },
      },{
        id: 'social-scholar',
        title: 'Google Scholar',
        section: 'Socials',
        handler: () => {
          window.open("https://scholar.google.com/citations?user=zs9DkEAAAAAJ", "_blank");
        },
      },{
        id: 'social-custom_social',
        title: 'Custom_social',
        section: 'Socials',
        handler: () => {
          window.open("https://www.haozhangcn.com/", "_blank");
        },
      },{
          id: 'lang-zh',
          title: 'zh',
          section: 'Languages',
          handler: () => {
            window.location.href = "/zh" + updatedUrl;
          },
        },{
      id: 'light-theme',
      title: 'Change theme to light',
      description: 'Change the theme of the site to Light',
      section: 'Theme',
      handler: () => {
        setThemeSetting("light");
      },
    },
    {
      id: 'dark-theme',
      title: 'Change theme to dark',
      description: 'Change the theme of the site to Dark',
      section: 'Theme',
      handler: () => {
        setThemeSetting("dark");
      },
    },
    {
      id: 'system-theme',
      title: 'Use system default theme',
      description: 'Change the theme of the site to System Default',
      section: 'Theme',
      handler: () => {
        setThemeSetting("system");
      },
    },];
